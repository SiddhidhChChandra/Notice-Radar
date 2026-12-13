"""Local JSON storage for development. Phase 3 adds DynamoDB and S3 behind the same methods."""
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
