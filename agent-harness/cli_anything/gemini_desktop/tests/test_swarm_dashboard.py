import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

BRIDGE_SCRIPTS = Path.home() / ".gemini" / "config" / "skills" / "bridge-mcp" / "scripts"
if str(BRIDGE_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRIDGE_SCRIPTS))

import swarm_board  # noqa: E402
import swarm_dashboard  # noqa: E402
from swarm_dashboard_ui import DASHBOARD_HTML  # noqa: E402


class TestSwarmDashboard(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.sid = swarm_board.create_swarm("UI Smoke Swarm", root=self.root)["swarm_id"]
        swarm_board.join_swarm(self.sid, "writer", role="writer", root=self.root)
        swarm_board.post_message(self.sid, "coordinator", "@writer hello", root=self.root)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), swarm_dashboard.make_handler(self.root))
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self._tmp.cleanup()

    def test_index_html_and_emil_design_constraints(self):
        with urllib.request.urlopen(f"{self.base}/", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            body = resp.read().decode("utf-8")
        self.assertIn("Gemini Swarm Board", body)
        self.assertNotIn("transition: all", DASHBOARD_HTML.lower())
        self.assertIn("prefers-reduced-motion", DASHBOARD_HTML)
        self.assertIn("hover: hover", DASHBOARD_HTML)
        self.assertIn("tabular-nums", DASHBOARD_HTML)

    def test_all_five_apple_avatars_served_and_traversal_blocked(self):
        for name in ("coordinator", "writer", "verifier", "researcher", "blocked"):
            with urllib.request.urlopen(f"{self.base}/assets/avatars/{name}.png", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("Content-Type"), "image/png")
                data = resp.read()
                self.assertTrue(data.startswith(b"\x89PNG"))

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base}/assets/avatars/../../swarm_board.py", timeout=5)
        self.assertEqual(ctx.exception.code, 404)

    def test_api_swarms_snapshot_and_post(self):
        with urllib.request.urlopen(f"{self.base}/api/swarms", timeout=5) as resp:
            sw = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(sw["ok"])
        self.assertEqual(sw["swarms"][0]["swarm_id"], self.sid)

        with urllib.request.urlopen(f"{self.base}/api/swarms/{self.sid}", timeout=5) as resp:
            snap = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(snap["last_seq"], 1)
        self.assertIn("writer", snap["members"])

        req = urllib.request.Request(
            f"{self.base}/api/swarms/{self.sid}/post",
            data=json.dumps({"sender": "writer", "text": "@coordinator [done] ready"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        # Prevent real toast popup during automated test
        from unittest import mock
        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            with urllib.request.urlopen(req, timeout=5) as resp:
                posted = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(posted["ok"])
        self.assertEqual(posted["entry"]["seq"], 2)

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base}/api/swarms/..%2F..%2Fetc", timeout=5)
        self.assertIn(ctx.exception.code, (400, 404))

    def test_desktop_switch_route(self):
        from unittest import mock
        fake_gd = mock.MagicMock()
        fake_gd.switch_chat.return_value = {"ok": True, "title": "Update AGY 2.42"}
        with mock.patch.object(swarm_board, "_import_gemini_desktop", return_value=fake_gd):
            req = urllib.request.Request(
                f"{self.base}/api/desktop/switch",
                data=json.dumps({"title": "Update AGY 2.42"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(data["ok"])
        fake_gd.switch_chat.assert_called_once_with(title="Update AGY 2.42")

    def test_create_room_and_dispatch_to_coordinator(self):
        from unittest import mock

        req_create = urllib.request.Request(
            f"{self.base}/api/swarms",
            data=json.dumps({"title": "Web Portfolio"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_create, timeout=5) as resp:
            created = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(created["ok"])
        new_sid = created["swarm_id"]

        fake_gd = mock.MagicMock()
        fake_gd.list_chats.side_effect = [
            {"chats": []},
            {"chats": [{"name": "Koordinator Web Portfolio"}]},
        ]
        fake_gd.new_chat.return_value = {"ok": True, "submitted": True}
        with mock.patch.object(swarm_board, "_import_gemini_desktop", return_value=fake_gd), \
             mock.patch.object(swarm_board.time, "sleep", return_value=None):
            req_post = urllib.request.Request(
                f"{self.base}/api/swarms/{new_sid}/post",
                data=json.dumps({
                    "text": "Buatkan web portfolio",
                    "send_to_desktop": True,
                    "mode": "task",
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_post, timeout=5) as resp:
                dispatched = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(dispatched["ok"])
        self.assertTrue(dispatched["launched_coordinator"])
        self.assertEqual(dispatched["chat_title"], "Koordinator Web Portfolio")

    def test_archive_delete_and_file_preview(self):
        # Archive & unarchive
        req_arch = urllib.request.Request(
            f"{self.base}/api/swarms/{self.sid}/archive",
            data=json.dumps({"archived": True}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_arch, timeout=5) as resp:
            arch = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(arch["ok"])
        self.assertEqual(arch["state"], "archived")

        # File preview
        sample = self.root / "sample.txt"
        sample.write_text("hello swarm preview", encoding="utf-8")
        q = urllib.request.quote(str(sample), safe="")
        with urllib.request.urlopen(f"{self.base}/api/file-preview?path={q}", timeout=5) as resp:
            prev = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(prev["ok"])
        self.assertEqual(prev["mode"], "content")
        self.assertIn("hello swarm preview", prev["content"])

        # Delete
        req_del = urllib.request.Request(
            f"{self.base}/api/swarms/{self.sid}/delete",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_del, timeout=5) as resp:
            deleted = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(deleted["ok"])
        self.assertTrue(deleted["deleted"])


if __name__ == "__main__":
    unittest.main()
