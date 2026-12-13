"""Storage. Local JSON files for development. AwsStore (below) offers the same methods on DynamoDB and S3."""
import json
import os
import threading
from pathlib import Path


class LocalStore:
    lock = threading.RLock()

    def __init__(self, root: str):
        self.root = Path(root)
        (self.root / "pdfs").mkdir(parents=True, exist_ok=True)
        self.index = self.root / "notices.json"

    def all(self) -> list[dict]:
        if not self.index.exists():
            return []
        return json.loads(self.index.read_text(encoding="utf-8"))

    def _write(self, notices: list[dict]) -> None:
        temp = self.index.with_suffix(".tmp")
        temp.write_text(json.dumps(notices, indent=2), encoding="utf-8")
        os.replace(temp, self.index)

    def save(self, notice: dict, pdf: bytes | None = None) -> None:
        with self.lock:
            if pdf is not None:
                (self.root / "pdfs" / f"{notice['id']}.pdf").write_bytes(pdf)
            others = [n for n in self.all() if n["id"] != notice["id"]]
            self._write([*others, notice])

    def pdf(self, notice_id: str) -> bytes | None:
        if not any(n["id"] == notice_id for n in self.all()):
            return None
        return (self.root / "pdfs" / f"{notice_id}.pdf").read_bytes()

    def delete(self, notice_id: str) -> bool:
        with self.lock:
            notices = self.all()
            kept = [n for n in notices if n["id"] != notice_id]
            if len(kept) == len(notices):
                return False
            self._write(kept)
            (self.root / "pdfs" / f"{notice_id}.pdf").unlink(missing_ok=True)
            return True


class AwsStore:
    """One DynamoDB item per notice; PDFs in a private S3 bucket."""
    lock = threading.RLock()  # only guards one Lambda instance; fine for a demo

    def __init__(self, table: str, bucket: str, region: str | None = None):
        import boto3
        self.table = boto3.resource("dynamodb", region_name=region).Table(table)
        self.s3 = boto3.client("s3", region_name=region)
        self.bucket = bucket

    def all(self) -> list[dict]:
        page = self.table.scan(ConsistentRead=True)
        items = page["Items"]
        while "LastEvaluatedKey" in page:
            page = self.table.scan(ConsistentRead=True, ExclusiveStartKey=page["LastEvaluatedKey"])
            items += page["Items"]
        return [json.loads(i["data"]) for i in items]

    def save(self, notice: dict, pdf: bytes | None = None) -> None:
        if pdf is not None:
            self.s3.put_object(Bucket=self.bucket, Key=f"pdfs/{notice['id']}.pdf", Body=pdf,
                               ContentType="application/pdf")
        self.table.put_item(Item={"id": notice["id"], "data": json.dumps(notice)})

    def pdf(self, notice_id: str) -> bytes | None:
        if "Item" not in self.table.get_item(Key={"id": notice_id}):
            return None
        return self.s3.get_object(Bucket=self.bucket, Key=f"pdfs/{notice_id}.pdf")["Body"].read()

    def delete(self, notice_id: str) -> bool:
        old = self.table.delete_item(Key={"id": notice_id}, ReturnValues="ALL_OLD")
        if "Attributes" not in old:
            return False
        self.s3.delete_object(Bucket=self.bucket, Key=f"pdfs/{notice_id}.pdf")
        return True
