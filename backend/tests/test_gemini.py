import io
import json
import urllib.request
from datetime import date

from noticeradar.gemini import extract_with_gemini

PAGES = ["Register by 15 December 2026."]


def test_reply_is_parsed_and_checked(monkeypatch):
    good = {"title": "Register", "due_date": "2026-12-15", "page": 1, "quote": PAGES[0]}
    reply = {"title": "T", "category": "events", "deadlines": [good, {**good, "due_date": "2026-12-20"}]}
    payload = {"candidates": [{"content": {"parts": [{"text": json.dumps(reply)}]}}]}
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: io.BytesIO(json.dumps(payload).encode()))
    notice, other = extract_with_gemini(PAGES, "x.pdf", date(2026, 12, 13))
    assert [str(d.due_date) for d in notice.deadlines] == ["2026-12-15"]
    assert other[0].startswith("Unverified AI suggestion")
