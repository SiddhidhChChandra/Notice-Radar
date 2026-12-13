import json
from datetime import date

from noticeradar.bedrock import extract_with_bedrock

PAGES = ["Date: 10 December 2026\nRegister by 15 December 2026,\n5:00 PM."]
GOOD = {"title": "Register", "due_date": "2026-12-15", "due_time": "17:00", "page": 1,
        "quote": "Register by 15 December 2026, 5:00 PM."}


class Fake:
    def __init__(self, deadlines):
        self.reply = "```json\n" + json.dumps({"title": "T", "category": "events", "deadlines": deadlines}) + "\n```"

    def converse(self, **kwargs):
        return {"output": {"message": {"content": [{"text": self.reply}]}}}


def run(deadlines):
    return extract_with_bedrock(PAGES, "x.pdf", date(2026, 12, 13), "m", "r", client=Fake(deadlines))


def test_supported_deadline_is_kept():
    notice, _ = run([GOOD])
    assert str(notice.deadlines[0].due_time) == "17:00:00"


def test_invented_quote_date_or_page_is_rejected():
    for bad in ({"quote": "Apply by 20 December 2026."}, {"due_date": "2026-12-20"},
                {"due_date": "2027-12-15"}, {"page": 2}, {"page": 0}):
        notice, other = run([{**GOOD, **bad}])
        assert notice.deadlines == [] and other[0].startswith("Unverified AI suggestion")


def test_unstated_time_is_dropped():
    assert run([{**GOOD, "due_time": "09:00"}])[0].deadlines[0].due_time is None


def test_missed_date_is_surfaced():
    assert any("Register by" in s for s in run([])[1])
