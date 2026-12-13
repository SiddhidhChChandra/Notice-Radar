"""One tiny Gemini call to prove the key and model work."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from noticeradar.gemini import ask  # noqa: E402

try:
    print("SUCCESS:", ask("Reply with JSON.", 'Return {"ok": true}'))
except Exception as exc:
    detail = exc.read().decode()[:600] if hasattr(exc, "read") else ""
    print("FAILED:", exc, detail)
