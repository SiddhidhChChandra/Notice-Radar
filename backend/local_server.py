"""Run the Lambda handler over plain HTTP for local development. Not for production."""
import base64
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).parent / "src"))
from noticeradar.app import lambda_handler  # noqa: E402
from noticeradar.pdf import MAX_BYTES  # noqa: E402


class Handler(BaseHTTPRequestHandler):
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


if __name__ == "__main__":
    print("NoticeRadar API on http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
