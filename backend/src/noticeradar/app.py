"""Lambda entry point for an API Gateway HTTP API (payload format 2.0).

The local dev server calls this same function, so local and cloud share one code path.
"""
import base64
import hashlib
import hmac
import json
import logging
import re
import uuid
from datetime import datetime
from urllib.parse import parse_qs, unquote
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from .bedrock import extract_with_bedrock
from .collisions import annotate, find_collisions
from .config import load_settings
from .extract import extract_notice
from .gemini import extract_with_gemini
from .models import Deadline
from .pdf import PdfError, extract_pages
from .static import serve
from .storage import AwsStore, LocalStore

log = logging.getLogger(__name__)


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def _now() -> datetime:
    return datetime.now(ZoneInfo(load_settings().timezone))


def _store() -> LocalStore | AwsStore:
    settings = load_settings()
    if settings.table:
        return AwsStore(settings.table, settings.bucket)
    return LocalStore(settings.data_dir)


def _check_code(event: dict) -> None:
    """A shared code keeps strangers from spending credits or deleting notices. Not real user login."""
    expected = load_settings().access_code
    if not expected:
        return
    headers = {k.lower(): v for k, v in event.get("headers", {}).items()}
    given = headers.get("x-access-code") or parse_qs(event.get("rawQueryString", "")).get("code", [""])[0]
    if not hmac.compare_digest(unquote(given).encode(), expected.encode()):
        raise ApiError(401, "Enter the access code.")


def _body(event: dict) -> bytes:
    raw = event.get("body") or ""
    return base64.b64decode(raw) if event.get("isBase64Encoded") else raw.encode()


def health(event: dict) -> tuple[int, dict]:
    settings = load_settings()
    return 200, {"status": "ok", "extractor": settings.extractor,
                 "today": _now().date().isoformat(), "timezone": settings.timezone}


def dashboard(event: dict) -> tuple[int, dict]:
    now = _now()
    notices = sorted(_store().all(), key=lambda n: n["uploaded_at"], reverse=True)
    deadlines = [{**annotate(d, n["category"], now), "notice_id": n["id"], "notice_title": n["title"], "extractor": n["extractor"]}
                 for n in notices for d in n["deadlines"]]
    deadlines.sort(key=lambda d: d["hours_left"])
    return 200, {"today": now.date().isoformat(), "notices": notices,
                 "deadlines": deadlines, "collisions": find_collisions(deadlines, now)}


def _extract(pages: list[str], filename: str):
    """Use Bedrock when configured; fall back to the rules so an upload never fails on AI trouble."""
    settings, today = load_settings(), _now().date()
    if settings.extractor == "gemini":
        try:
            return (*extract_with_gemini(pages, filename, today), "gemini", None)
        except Exception as exc:
            log.exception("Gemini extraction failed")
            return (*extract_notice(pages, filename, today), "local",
                    f"AI was unavailable ({type(exc).__name__}), so text rules were used.")
    if settings.extractor == "bedrock":
        try:
            return (*extract_with_bedrock(pages, filename, today, settings.model_id, settings.region),
                    "bedrock", None)
        except Exception as exc:
            log.exception("Bedrock extraction failed")
            return (*extract_notice(pages, filename, today), "local",
                    f"AI was unavailable ({type(exc).__name__}), so text rules were used.")
    return (*extract_notice(pages, filename, today), "local", None)


def upload(event: dict) -> tuple[int, dict]:
    headers = {k.lower(): v for k, v in event.get("headers", {}).items()}
    if not headers.get("content-type", "").startswith("application/pdf"):
        raise ApiError(415, "Send a PDF file.")
    data = _body(event)
    pages = extract_pages(data)
    filename = unquote(headers.get("x-filename", "notice.pdf"))[:150]
    digest = hashlib.sha256(data).hexdigest()
    store = _store()
    with store.lock:
        if any(n["sha256"] == digest for n in store.all()):
            raise ApiError(409, "You already uploaded this notice.")
        notice, skipped, used, warning = _extract(pages, filename)
        for deadline in notice.deadlines:
            deadline.id = uuid.uuid4().hex
        record = {**notice.model_dump(mode="json"), "id": uuid.uuid4().hex, "filename": filename,
                  "sha256": digest, "uploaded_at": _now().isoformat(),
                  "other_dates": skipped, "extractor": used, "warning": warning}
        store.save(record, data)
    return 201, record


def update_deadline(event: dict, notice_id: str, deadline_id: str) -> tuple[int, dict]:
    try:
        changes = json.loads(_body(event))
    except ValueError:
        raise ApiError(400, "Invalid request.") from None
    if not isinstance(changes, dict) or not changes \
            or set(changes) - {"title", "due_date", "due_time", "confirm", "done"}:
        raise ApiError(400, "Invalid request.")
    store = _store()
    with store.lock:
        notice = next((n for n in store.all() if n["id"] == notice_id), None)
        current = next((d for d in notice["deadlines"] if d["id"] == deadline_id), None) if notice else None
        if current is None:
            raise ApiError(404, "Deadline not found.")
        confirm = changes.pop("confirm", False)
        updated = Deadline.model_validate({**current, **changes}).model_dump(mode="json")
        edited = any(updated[k] != current[k] for k in ("title", "due_date", "due_time"))
        if edited:
            updated["status"] = "corrected"
            updated["year_inferred"] = False
            if updated["due_date"] != current["due_date"]:
                updated["extracted_date"] = current["extracted_date"] or current["due_date"]
        elif confirm and current["status"] == "unverified":
            updated["status"] = "confirmed"
        current.update(updated)
        store.save(notice)
    return 200, current


def delete_notice(event: dict, notice_id: str) -> tuple[int, dict]:
    if not _store().delete(notice_id):
        raise ApiError(404, "Notice not found.")
    return 200, {"deleted": notice_id}


def get_pdf(event: dict, notice_id: str) -> tuple[int, bytes]:
    data = _store().pdf(notice_id)
    if data is None:
        raise ApiError(404, "Notice not found.")
    return 200, data


_ID = r"([0-9a-f]{32})"
ROUTES = [
    ("GET", r"/api/health", health),
    ("GET", r"/api/dashboard", dashboard),
    ("POST", r"/api/notices", upload),
    ("GET", rf"/api/notices/{_ID}/pdf", get_pdf),
    ("DELETE", rf"/api/notices/{_ID}", delete_notice),
    ("PATCH", rf"/api/notices/{_ID}/deadlines/{_ID}", update_deadline),
]


def lambda_handler(event: dict, context: object = None) -> dict:
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("rawPath", "")
    if method == "GET" and not path.startswith("/api"):
        return serve(path)
    try:
        if path != "/api/health":
            _check_code(event)
        for verb, pattern, handler in ROUTES:
            match = re.fullmatch(pattern, path)
            if verb == method and match:
                status, body = handler(event, *match.groups())
                break
        else:
            status, body = 404, {"error": "Not found"}
    except ApiError as exc:
        status, body = exc.status, {"error": str(exc)}
    except PdfError as exc:
        status, body = 422, {"error": str(exc)}
    except ValidationError:
        status, body = 422, {"error": "Check the title, date and time."}
    except Exception:
        log.exception("Unhandled error on %s %s", method, path)
        status, body = 500, {"error": "Something went wrong on the server"}
    binary = isinstance(body, bytes)
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/pdf" if binary else "application/json",
                    "X-Content-Type-Options": "nosniff",
                    "Access-Control-Allow-Origin": load_settings().allowed_origin},
        "body": base64.b64encode(body).decode() if binary else json.dumps(body),
        "isBase64Encoded": binary,
    }
