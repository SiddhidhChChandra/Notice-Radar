"""Serve the built frontend from the Lambda package, so one HTTPS URL runs the whole app."""
import base64
import mimetypes
import os
from pathlib import Path

mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("text/javascript", ".js")


def serve(path: str) -> dict:
    root = Path(os.getenv("STATIC_DIR", Path(__file__).resolve().parents[1] / "static")).resolve()
    target = (root / path.lstrip("/")).resolve()
    if path == "/":
        target = root / "index.html"
    if not target.is_relative_to(root) or not target.is_file():
        return {"statusCode": 404, "headers": {"Content-Type": "text/plain"}, "body": "Not found"}
    return {
        "statusCode": 200,
        "headers": {"Content-Type": mimetypes.guess_type(target.name)[0] or "application/octet-stream",
                    "X-Content-Type-Options": "nosniff"},
        "body": base64.b64encode(target.read_bytes()).decode(),
        "isBase64Encoded": True,
    }
