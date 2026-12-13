import base64
import json
from pathlib import Path

import boto3
import pytest

moto = pytest.importorskip("moto")
from noticeradar.app import lambda_handler  # noqa: E402

SAMPLE = Path(__file__).parents[2] / "samples" / "scholarship.pdf"


@pytest.fixture
def aws(monkeypatch):
    for k, v in {"AWS_DEFAULT_REGION": "ap-southeast-2", "AWS_ACCESS_KEY_ID": "x", "AWS_SECRET_ACCESS_KEY": "x",
                 "TABLE_NAME": "t", "BUCKET_NAME": "notice-bucket", "ACCESS_CODE": "letmein-123"}.items():
        monkeypatch.setenv(k, v)
    with moto.mock_aws():
        boto3.client("dynamodb").create_table(
            TableName="t", BillingMode="PAY_PER_REQUEST",
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}])
        boto3.client("s3").create_bucket(Bucket="notice-bucket",
                                         CreateBucketConfiguration={"LocationConstraint": "ap-southeast-2"})
        yield


def call(method, path, body=b"", code="letmein-123", query=""):
    return lambda_handler({"rawPath": path, "rawQueryString": query,
                           "headers": {"content-type": "application/pdf", "x-access-code": code},
                           "body": base64.b64encode(body).decode(), "isBase64Encoded": True,
                           "requestContext": {"http": {"method": method}}})


def test_cloud_storage_round_trip(aws):
    res = call("POST", "/api/notices", SAMPLE.read_bytes())
    assert res["statusCode"] == 201
    nid = json.loads(res["body"])["id"]
    assert len(json.loads(call("GET", "/api/dashboard")["body"])["deadlines"]) == 1
    assert call("GET", f"/api/notices/{nid}/pdf", code="", query="code=letmein-123")["statusCode"] == 200
    assert call("DELETE", f"/api/notices/{nid}")["statusCode"] == 200
    assert call("DELETE", f"/api/notices/{nid}")["statusCode"] == 404


def test_wrong_code_is_refused(aws):
    for bad in ("", "nope"):
        assert call("GET", "/api/dashboard", code=bad)["statusCode"] == 401
    assert call("GET", "/api/health", code="")["statusCode"] == 200


def test_static_files_cannot_escape(tmp_path, monkeypatch):
    (tmp_path / "static").mkdir()
    (tmp_path / "static" / "index.html").write_text("hi")
    (tmp_path / "secret").write_text("no")
    monkeypatch.setenv("STATIC_DIR", str(tmp_path / "static"))
    assert call("GET", "/")["statusCode"] == 200
    assert call("GET", "/../secret")["statusCode"] == 404
