import base64
import json
from datetime import date, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from noticeradar.app import lambda_handler
from noticeradar.collisions import annotate, find_collisions
from noticeradar.dates import find_dates, find_times
from noticeradar.extract import extract_notice

SAMPLES = Path(__file__).parents[2] / "samples"
NOW = datetime(2026, 12, 13, 12, 0, tzinfo=ZoneInfo("Asia/Kolkata"))


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))


def call(method, path, body=b"", content_type="application/json"):
    res = lambda_handler({"rawPath": path, "headers": {"content-type": content_type},
                          "body": base64.b64encode(body).decode(), "isBase64Encoded": True,
                          "requestContext": {"http": {"method": method}}})
    return res["statusCode"], res


def upload(name):
    status, res = call("POST", "/api/notices", (SAMPLES / name).read_bytes(), "application/pdf")
    return status, json.loads(res["body"])


@pytest.mark.parametrize("text", ["15 December 2026", "15th Dec, 2026", "December 15, 2026",
                                  "15/12/2026", "15.12.2026", "2026-12-15", "15-Dec-2026"])
def test_date_formats(text):
    assert [f.value for f in find_dates(f"by {text}", date(2026, 12, 13))] == [date(2026, 12, 15)]


def test_missing_year_is_flagged_and_rolls_over():
    (found,) = find_dates("by 5 January", date(2026, 12, 13))
    assert found.value == date(2027, 1, 5) and found.year_inferred


def test_non_dates_and_impossible_dates_are_ignored():
    assert find_dates("30 February 2026, room 15, you may 2 apply", date(2026, 1, 1)) == []


def test_times():
    assert find_times("by 5:00 PM or 17:30 hrs or 12 a.m.") == [time(17, 0), time(17, 30), time(0, 0)]


def test_wrapped_sentence_is_rejoined():
    page = "Subject: Fees\nAll students are informed that the fee must be paid on or before\n18 December 2026 at the counter."
    notice, _ = extract_notice([page], "x.pdf", date(2026, 12, 13))
    assert [d.due_date for d in notice.deadlines] == [date(2026, 12, 18)]
    assert notice.deadlines[0].source_sentence.startswith("All students")


def test_upload_extracts_evidence():
    status, notice = upload("internship-registration.pdf")
    assert status == 201 and notice["category"] == "internships"
    (d,) = notice["deadlines"]
    assert (d["due_date"], d["due_time"], d["page"]) == ("2026-12-15", "17:00:00", 2)
    assert "registration by 15 December" in d["source_sentence"]
    assert any("10 December" in s for s in notice["other_dates"])  # issue date is not a deadline


def test_range_keeps_only_closing_date():
    _, notice = upload("scholarship.pdf")
    assert [d["due_date"] for d in notice["deadlines"]] == ["2026-12-16"]


def test_table_rows():
    _, notice = upload("assignment-and-exams.pdf")
    got = [(d["due_date"], d["due_time"], d["title"]) for d in notice["deadlines"][1:]]
    assert got == [("2026-12-22", "10:00:00", "Operating Systems Lab Exam"),
                   ("2026-12-23", "14:00:00", "Computer Networks Lab Exam")]
    assert notice["deadlines"][0]["year_inferred"]


def test_duplicate_and_bad_files():
    upload("scholarship.pdf")
    assert upload("scholarship.pdf")[0] == 409
    assert call("POST", "/api/notices", b"hello", "application/pdf")[0] == 422
    assert call("POST", "/api/notices", b"%PDF", "text/plain")[0] == 415


def test_correct_confirm_pdf_delete():
    _, notice = upload("scholarship.pdf")
    base = f"/api/notices/{notice['id']}"
    url = f"{base}/deadlines/{notice['deadlines'][0]['id']}"
    assert json.loads(call("PATCH", url, b'{"confirm": true}')[1]["body"])["status"] == "confirmed"
    fixed = json.loads(call("PATCH", url, b'{"due_date": "2026-12-17"}')[1]["body"])
    assert (fixed["status"], fixed["extracted_date"]) == ("corrected", "2026-12-16")
    assert call("PATCH", url, b'{"due_date": "2026-02-30"}')[0] == 422
    assert call("PATCH", url, b'{"source_sentence": "x"}')[0] == 400
    assert call("GET", f"{base}/pdf")[1]["isBase64Encoded"]
    assert call("DELETE", base)[0] == 200
    assert call("GET", f"{base}/pdf")[0] == 404


def item(i, day, done=False, due_time=None):
    return {"id": i, "due_date": day, "due_time": due_time, "done": done}


def test_collisions():
    items = [item("a", "2026-12-15"), item("b", "2026-12-15"), item("c", "2026-12-16"),
             item("d", "2026-12-25"), item("done", "2026-12-15", done=True), item("past", "2026-12-12")]
    (group,) = find_collisions(items, NOW)
    assert group["ids"] == ["a", "b", "c"] and group["severity"] == "high"


def test_48_hour_boundary():
    pair = [item("a", "2026-12-15", due_time="10:00"), item("b", "2026-12-17", due_time="10:00")]
    assert len(find_collisions(pair, NOW)) == 1
    pair[1]["due_time"] = "10:01"
    assert find_collisions(pair, NOW) == []


def test_overdue_and_priority():
    assert annotate(item("a", "2026-12-12"), "clubs", NOW)["overdue"]
    assert annotate(item("a", "2026-12-13"), "examinations", NOW)["priority"] == "high"


def test_letterhead_is_not_part_of_the_quote():
    _, notice = upload("internship-registration.pdf")
    assert notice["deadlines"][0]["source_sentence"].startswith("Interested students")
