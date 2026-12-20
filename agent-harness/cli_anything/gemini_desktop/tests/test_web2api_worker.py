import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

BRIDGE_SCRIPTS = Path.home() / ".gemini" / "config" / "skills" / "bridge-mcp" / "scripts"
if str(BRIDGE_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRIDGE_SCRIPTS))

import swarm_board  # noqa: E402
import web2api_worker  # noqa: E402


class _MockGatewayState:
    def __init__(self):
        self.calls = 0
        self.last_requests = []
        self.fail_next = False


def _start_mock_gateway(state: _MockGatewayState):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def _json(self, code: int, payload: dict):
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):  # noqa: N802
            if self.path == "/":
                self._json(
                    200,
                    {
                        "status": "ok",
                        "name": "gemini-omni-gateway",
                        "version": "0.6.2-mock",
                        "account_tier": "pro",
                        "models": ["gemini-2.5-flash", "gemini-2.5-pro"],
                    },
                )
                return
            if self.path == "/v1/models":
                self._json(
                    200,
                    {
                        "object": "list",
                        "account_tier": "pro",
                        "data": [{"id": "gemini-2.5-flash"}, {"id": "gemini-2.5-pro"}],
                    },
                )
                return
            self._json(404, {"error": "not found"})

        def do_POST(self):  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            state.last_requests.append((self.path, body))
            if state.fail_next:
                state.fail_next = False
                self._json(429, {"error": {"message": "rate limited"}})
                return

            if self.path == "/v1/chat/completions":
                state.calls += 1
                # First call triggers swarm_task + swarm_post tool calls
                if state.calls == 1:
                    self._json(
                        200,
                        {
                            "choices": [
                                {
                                    "message": {
                                        "role": "assistant",
                                        "content": "",
                                        "tool_calls": [
                                            {
                                                "id": "tc_1",
                                                "type": "function",
                                                "function": {
                                                    "name": "swarm_task",
                                                    "arguments": json.dumps(
                                                        {
                                                            "tasks": [
                                                                {"title": "Analyze API", "status": "done"}
                                                            ],
                                                            "current_task": "Reporting",
                                                        }
                                                    ),
                                                },
                                            },
                                            {
                                                "id": "tc_2",
                                                "type": "function",
                                                "function": {
                                                    "name": "swarm_post",
                                                    "arguments": json.dumps(
                                                        {"text": "@coordinator [done] analysis complete"}
                                                    ),
                                                },
                                            },
                                        ],
                                    }
                                }
                            ]
                        },
                    )
                    return
                self._json(
                    200,
                    {
                        "choices": [
                            {
                                "message": {
                                    "role": "assistant",
                                    "content": "All done and reported.",
                                }
                            }
                        ]
                    },
                )
                return

            if self.path == "/v1/agent/run":
                self._json(200, {"output": "Agent finished cleanly"})
                return

            self._json(404, {"error": "not found"})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}"


class TestWeb2ApiWorker(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.state = _MockGatewayState()
        self.server, self.url = _start_mock_gateway(self.state)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self._tmp.cleanup()

    def test_health_and_models(self):
        h = web2api_worker.check_gateway_health(base_url=self.url)
        self.assertTrue(h["online"])
        self.assertEqual(h["name"], "gemini-omni-gateway")
        self.assertIn("gemini-2.5-flash", h["models"])

        m = web2api_worker.list_models(base_url=self.url)
        self.assertTrue(m["ok"])
        self.assertEqual(m["models"], ["gemini-2.5-flash", "gemini-2.5-pro"])

    def test_tool_calling_loop_and_session_followup(self):
        sid = swarm_board.create_swarm("Web2API Test", root=self.root)["swarm_id"]
        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            res = web2api_worker.run_worker_turn(
                swarm_id=sid,
                name="researcher",
                role="researcher",
                prompt="Analyze API endpoints",
                base_url=self.url,
                model="gemini-2.5-flash",
                root=self.root,
            )
        self.assertTrue(res["ok"])
        self.assertTrue(res["posted_done"])
        self.assertEqual(res["steps"], 2)
        self.assertTrue(Path(res["session_file"]).is_file())

        st = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st["members"]["researcher"]["status"], "done")
        self.assertEqual(st["members"]["researcher"]["progress"], {"done": 1, "total": 1})

        # Follow-up reuses session history
        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            res2 = web2api_worker.run_worker_turn(
                swarm_id=sid,
                name="researcher",
                role="researcher",
                prompt="Give one bullet summary",
                base_url=self.url,
                model="gemini-2.5-flash",
                reset_session=False,
                root=self.root,
            )
        self.assertTrue(res2["ok"])
        sent_msgs = self.state.last_requests[-1][1]["messages"]
        self.assertTrue(any(m.get("content") == "Analyze API endpoints" for m in sent_msgs))

    def test_error_posts_blocker(self):
        sid = swarm_board.create_swarm("Error Test", root=self.root)["swarm_id"]
        self.state.fail_next = True
        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            res = web2api_worker.run_worker_turn(
                swarm_id=sid,
                name="writer",
                role="writer",
                prompt="Do task",
                base_url=self.url,
                model="gemini-2.5-flash",
                root=self.root,
            )
        self.assertFalse(res["ok"])
        st = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st["members"]["writer"]["status"], "blocked")

    def test_spawn_and_followup_web2api_dry_run_no_uia(self):
        sid = swarm_board.create_swarm("DryRun Web2API", root=self.root)["swarm_id"]
        with mock.patch.object(swarm_board, "_import_gemini_desktop") as mock_gd:
            res = swarm_board.spawn_worker_chat(
                swarm_id=sid,
                name="analyst",
                role="researcher",
                brief="Check logs",
                mode="web2api",
                model="gemini-2.5-pro",
                dry_run=True,
                root=self.root,
            )
            fup = swarm_board.followup_worker(
                swarm_id=sid,
                name="analyst",
                message="Also check metrics",
                dry_run=True,
                root=self.root,
            )
        mock_gd.assert_not_called()
        self.assertTrue(res["ok"])
        self.assertTrue(res["spawned_headless"])
        self.assertFalse(res["spawned_in_desktop"])
        self.assertEqual(res["engine"], "web2api")
        self.assertTrue(fup["ok"])
        self.assertTrue(fup["reused_session"])


if __name__ == "__main__":
    unittest.main()
