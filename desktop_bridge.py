from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from agent import StudySecretaryAgent
from agent_api import run_task


class BridgeState:
    def __init__(self) -> None:
        self.agent = StudySecretaryAgent()


class AgentBridgeHandler(BaseHTTPRequestHandler):
    state: BridgeState

    def do_OPTIONS(self) -> None:
        self.send_empty(204)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/health":
            self.send_json({"status": "ok", "service": "study-secretary-bridge"})
            return
        if path == "/status":
            self.send_json(
                {
                    "status": "ok",
                    "answer_model": self.state.agent.llm.status(),
                    "retrieval": self.state.agent.retrieval_status(),
                }
            )
            return
        self.send_json({"status": "error", "error": f"Unknown GET path `{path}`."}, status=404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/task":
            self.send_json({"status": "error", "error": f"Unknown POST path `{path}`."}, status=404)
            return
        try:
            payload = self.read_json()
        except ValueError as exc:
            self.send_json({"status": "error", "error": str(exc)}, status=400)
            return
        result = run_task(payload, self.state.agent)
        self.send_json(result)

    def read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON: {exc}") from exc
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        return data

    def send_empty(self, status: int = 204) -> None:
        self.send_response(status)
        self.send_common_headers()
        self.end_headers()

    def send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_common_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_common_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def log_message(self, format: str, *args: Any) -> None:
        # Keep desktop stdout readable; errors still surface through responses.
        return


def make_server(host: str, port: int) -> ThreadingHTTPServer:
    handler = AgentBridgeHandler
    handler.state = BridgeState()
    return ThreadingHTTPServer((host, port), handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="Study Secretary local desktop bridge")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    server = make_server(args.host, args.port)
    print(f"Study Secretary bridge listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
