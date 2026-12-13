import json

import pytest
from pydantic import ValidationError

from noticeradar.app import lambda_handler
from noticeradar.models import Deadline


def call(path, method="GET"):
    return lambda_handler({"rawPath": path, "requestContext": {"http": {"method": method}}})


def test_health():
    res = call("/api/health")
    assert res["statusCode"] == 200
    assert json.loads(res["body"])["status"] == "ok"


def test_unknown_route_is_404():
    assert call("/api/nope")["statusCode"] == 404


def test_deadline_without_evidence_is_rejected():
    with pytest.raises(ValidationError):
        Deadline(title="Apply", due_date="2026-12-15", source_sentence="  ")


def test_impossible_date_is_rejected():
    with pytest.raises(ValidationError):
        Deadline(title="Apply", due_date="2026-02-30", source_sentence="Apply by 30 February.")


def test_missing_time_stays_missing():
    d = Deadline(title="Apply", due_date="2026-12-15", source_sentence="Apply by 15 December.")
    assert d.due_time is None and d.status == "unverified"
