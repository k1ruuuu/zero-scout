import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading

from helpers import run_cli
from zero_scout.manifest import ROOT
from zero_scout.online import fetch, post_json

CASES = ROOT / "resources/local-fixtures/evaluation-cases.json"
ANSWERS = ROOT / "resources/local-fixtures/evaluation-answers.json"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        return

    def do_GET(self):
        payload = {"schema_version": 1, "ok": True, "path": self.path}
        self._send(payload)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        request = json.loads(self.rfile.read(length) or b"{}")
        cases = json.loads(CASES.read_text(encoding="utf-8"))
        content = json.dumps([{"id": row["id"], "disposition": "expected-behavior"}
                              for row in cases["cases"]])
        self._send({"choices": [{"message": {"content": content}}], "echo": request.get("model")})

    def _send(self, payload):
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{httpd.server_port}"


def test_fetch_and_post_json():
    httpd, base = server()
    try:
        assert fetch(base + "/cases")["ok"] is True
        assert post_json(base + "/v1/chat", {"model": "x"})["echo"] == "x"
    finally:
        httpd.shutdown()


def test_eval_score_accepts_urls():
    httpd, base = server()
    try:
        result = run_cli("eval-score", "--cases-url", base + "/cases",
                         "--answers-url", base + "/answers",
                         "--predictions-url", base + "/predictions")
        assert result.returncode == 1, result.stderr
        assert "expected schema_version 1 and cases" in result.stderr
    finally:
        httpd.shutdown()


def test_eval_online_calls_endpoint_and_scores():
    httpd, base = server()
    try:
        result = run_cli("eval-online", str(CASES), str(ANSWERS),
                         "--endpoint", base + "/v1/chat", "--model", "test-model")
        assert result.returncode == 0, result.stderr
        payload = json.loads(result.stdout)
        assert payload["online_prediction"] is True
        assert payload["score"]["model_invoked"] is False
    finally:
        httpd.shutdown()


def test_source_requires_path_or_url():
    result = run_cli("advisory-refresh")
    assert result.returncode == 1
    assert "provide a path or --url" in result.stderr
