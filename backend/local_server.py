"""Run the app over plain HTTP: local development, or a small single-instance demo host."""
import base64
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).parent / "src"))
from noticeradar.app import lambda_handler  # noqa: E402
from noticeradar.pdf import MAX_BYTES  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    timeout = 60

    def _handle(self):
        url = urlsplit(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 <= length <= MAX_BYTES:
            self.close_connection = True
            self.send_response(413)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error": "That PDF is larger than 4 MB."}')
            return
        result = lambda_handler({
            "rawPath": url.path,
            "rawQueryString": url.query,
            "headers": {k.lower(): v for k, v in self.headers.items()},
            "body": base64.b64encode(self.rfile.read(length)).decode(),
            "isBase64Encoded": True,
            "requestContext": {"http": {"method": self.command}},
        })
        self.send_response(result["statusCode"])
        for key, value in result["headers"].items():
            self.send_header(key, value)
        self.end_headers()
        body = result["body"]
        self.wfile.write(base64.b64decode(body) if result["isBase64Encoded"] else body.encode())

    do_GET = do_POST = do_PATCH = do_DELETE = _handle


def seed_samples():
    """Free hosts wipe their disk on restart, so refill an empty demo with the sample notices."""
    def call(method, path, body=b""):
        return lambda_handler({"rawPath": path, "body": base64.b64encode(body).decode(), "isBase64Encoded": True,
                               "headers": {"content-type": "application/pdf",
                                           "x-access-code": os.getenv("ACCESS_CODE", "")},
                               "requestContext": {"http": {"method": method}}})
    if '"notices": []' not in call("GET", "/api/dashboard")["body"]:
        return
    for pdf in sorted((Path(__file__).parent.parent / "samples").glob("*.pdf")):
        print("Sample", pdf.name, call("POST", "/api/notices", pdf.read_bytes())["statusCode"], flush=True)


if __name__ == "__main__":
    address = (os.getenv("HOST", "127.0.0.1"), int(os.getenv("PORT", "8000")))
    server = ThreadingHTTPServer(address, Handler)
    print(f"NoticeRadar API on http://{address[0]}:{address[1]}", flush=True)
    if os.getenv("SEED_SAMPLES") == "1":
        threading.Thread(target=seed_samples, daemon=True).start()
    server.serve_forever()
