"""Local, key-free web UI for the existing CLI fixture. Never invokes live APIs."""
from __future__ import annotations
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
IS_AEO = (ROOT / "tracker.py").exists()
SAMPLE = ROOT / ("sample_audit.json" if IS_AEO else "outreach_queue.json")


def run_fixture(threshold: int = 60) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "report.json"
        if IS_AEO:
            command = [sys.executable, "tracker.py", "--dry-run", "--out", tmp]
            path = Path(tmp) / "audit.json"
        else:
            command = [sys.executable, "agent.py", "--dry-run", "--threshold", str(threshold), "--output", str(path)]
        subprocess.run(command, cwd=ROOT, check=True, capture_output=True, timeout=30)
        return json.loads(path.read_text())


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        super().end_headers()

    def payload(self, obj: dict, status: int = 200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urlsplit(self.path).path == "/api/sample":
            self.payload(json.loads(SAMPLE.read_text()))
        else:
            super().do_GET()

    def do_POST(self):
        if self.path != "/api/run":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 1024:
                self.payload({"error": "Invalid request size"}, 400)
                return
            data = json.loads(self.rfile.read(size) or b"{}")
            threshold = data.get("threshold", 60)
            if type(threshold) is not int or not 0 <= threshold <= 100:
                self.payload({"error": "Threshold must be an integer from 0 to 100"}, 400)
                return
            self.payload(run_fixture(threshold))
        except (ValueError, AttributeError, TypeError):
            self.payload({"error": "Invalid request"}, 400)
        except (subprocess.SubprocessError, OSError):
            self.payload({"error": "Fixture execution failed; check local dependencies"}, 500)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765 if IS_AEO else 8766)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(ROOT / "web")))
    print(f"Dashboard: http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()
