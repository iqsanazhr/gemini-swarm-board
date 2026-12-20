import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

BRIDGE_SCRIPTS = Path.home() / ".gemini" / "config" / "skills" / "bridge-mcp" / "scripts"
if str(BRIDGE_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(BRIDGE_SCRIPTS))

import swarm_board  # noqa: E402


class TestSwarmBoard(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_create_join_post_read_and_status(self):
        created = swarm_board.create_swarm("Auth Refactor", root=self.root)
        self.assertTrue(created["ok"])
        sid = created["swarm_id"]

        swarm_board.join_swarm(sid, "backend", role="author", root=self.root)
        p1 = swarm_board.post_message(
            sid, "coordinator", "@backend implement login", root=self.root
        )
        self.assertEqual(p1["entry"]["seq"], 1)
        self.assertIn("backend", p1["entry"]["mentions"])

        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            p2 = swarm_board.post_message(
                sid, "backend", "@coordinator [done] login ready", root=self.root
            )
        self.assertEqual(p2["entry"]["seq"], 2)

        board = swarm_board.read_board(sid, since=1, root=self.root)
        self.assertEqual(board["count"], 1)
        self.assertEqual(board["messages"][0]["sender"], "backend")

        st = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st["last_seq"], 2)
        self.assertEqual(st["members"]["backend"]["status"], "done")

    def test_wait_finds_mention_and_times_out_cleanly(self):
        sid = swarm_board.create_swarm("Wait Test", root=self.root)["swarm_id"]
        swarm_board.join_swarm(sid, "verifier", role="verifier", root=self.root)

        # Immediate timeout with no messages
        res_empty = swarm_board.wait_for_messages(
            sid, "verifier", since=0, timeout_sec=0, root=self.root
        )
        self.assertTrue(res_empty["timed_out"])
        self.assertEqual(res_empty["messages"], [])

        # Mention arrives before wait
        swarm_board.post_message(sid, "backend", "@verifier check #1", root=self.root)
        res_hit = swarm_board.wait_for_messages(
            sid, "verifier", since=0, timeout_sec=2, root=self.root
        )
        self.assertFalse(res_hit["timed_out"])
        self.assertEqual(len(res_hit["messages"]), 1)

    def test_file_lock_conflict_and_release(self):
        sid = swarm_board.create_swarm("Lock Test", root=self.root)["swarm_id"]
        target = str(self.root / "app.py")

        l1 = swarm_board.acquire_lock(sid, "backend", target, note="edit auth", root=self.root)
        self.assertTrue(l1["ok"])

        l2 = swarm_board.acquire_lock(sid, "frontend", target, root=self.root)
        self.assertFalse(l2["ok"])
        self.assertTrue(l2["conflict"])
        self.assertEqual(l2["held_by"], "backend")

        u_bad = swarm_board.release_lock(sid, "frontend", target, root=self.root)
        self.assertFalse(u_bad["ok"])

        u_ok = swarm_board.release_lock(sid, "backend", target, root=self.root)
        self.assertTrue(u_ok["ok"])
        self.assertTrue(u_ok["released"])

    def test_concurrent_posts_keep_unique_monotonic_seqs(self):
        sid = swarm_board.create_swarm("Concurrency", root=self.root)["swarm_id"]
        errors = []

        def worker(idx: int):
            try:
                for j in range(5):
                    swarm_board.post_message(
                        sid, f"w{idx}", f"msg {idx}-{j}", root=self.root
                    )
            except Exception as exc:
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(errors, [])
        board = swarm_board.read_board(sid, since=0, root=self.root)
        seqs = [m["seq"] for m in board["messages"]]
        self.assertEqual(seqs, list(range(1, 21)))

    def test_spawn_worker_chat_uses_desktop_new_chat(self):
        sid = swarm_board.create_swarm("Spawn Test", root=self.root)["swarm_id"]
        fake_gd = mock.MagicMock()
        fake_gd.new_chat.return_value = {"ok": True, "action": "new_chat", "submitted": True}

        with mock.patch.object(swarm_board, "_import_gemini_desktop", return_value=fake_gd):
            res = swarm_board.spawn_worker_chat(
                sid,
                name="verifier",
                role="verifier",
                brief="Check the tests",
                dry_run=True,
                root=self.root,
            )

        self.assertTrue(res["ok"])
        self.assertTrue(res["spawned_in_desktop"])
        fake_gd.new_chat.assert_called_once()
        kwargs = fake_gd.new_chat.call_args.kwargs
        self.assertIn(sid, kwargs["prompt"])
        self.assertEqual(kwargs["mode"], "task")
        self.assertTrue(kwargs["dry_run"])

    def test_status_tag_only_triggers_when_leading(self):
        sid = swarm_board.create_swarm("Tag Test", root=self.root)["swarm_id"]
        swarm_board.join_swarm(sid, "worker", role="author", root=self.root)
        swarm_board.post_message(
            sid,
            "coordinator",
            "@worker please report [done] when finished",
            root=self.root,
        )
        st = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st["members"]["coordinator"]["status"], "working")

        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            swarm_board.post_message(
                sid,
                "worker",
                "@coordinator [done] finished cleanly",
                root=self.root,
            )
        st2 = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st2["members"]["worker"]["status"], "done")

    def test_detect_new_chat_title(self):
        before = ["Old Chat A", "Old Chat B"]
        after = ["Writer Auth Task", "Old Chat A", "Old Chat B"]
        self.assertEqual(swarm_board.detect_new_chat_title(before, after), "Writer Auth Task")
        self.assertIsNone(swarm_board.detect_new_chat_title(before, before))

    def test_spawn_captures_chat_title_and_followup_reuses_it(self):
        sid = swarm_board.create_swarm("Followup Test", root=self.root)["swarm_id"]
        fake_gd = mock.MagicMock()
        fake_gd.list_chats.side_effect = [
            {"chats": [{"name": "Existing Chat"}]},
            {"chats": [{"name": "Worker Backend Auth"}, {"name": "Existing Chat"}]},
        ]
        fake_gd.new_chat.return_value = {"ok": True, "submitted": True}
        fake_gd.send_prompt.return_value = {"ok": True, "submitted": True}

        with mock.patch.object(swarm_board, "_import_gemini_desktop", return_value=fake_gd), \
             mock.patch.object(swarm_board.time, "sleep", return_value=None):
            sp = swarm_board.spawn_worker_chat(
                sid,
                name="writer",
                role="writer",
                brief="Write auth.py",
                dry_run=False,
                capture_title_timeout=2.0,
                root=self.root,
            )
            self.assertEqual(sp["chat_title"], "Worker Backend Auth")

            fu = swarm_board.followup_worker(
                sid,
                name="writer",
                message="Tambahkan validasi email",
                dry_run=False,
                root=self.root,
            )
            self.assertTrue(fu["ok"])
            self.assertTrue(fu["reused_chat"])
            self.assertEqual(fu["chat_title"], "Worker Backend Auth")
            fake_gd.send_prompt.assert_called_once()
            self.assertEqual(fake_gd.send_prompt.call_args.kwargs["chat_title"], "Worker Backend Auth")

    def test_followup_fallback_auto_respawn_when_chat_title_missing(self):
        sid = swarm_board.create_swarm("Respawn Test", root=self.root)["swarm_id"]
        swarm_board.join_swarm(sid, "writer", role="writer", root=self.root)
        fake_gd = mock.MagicMock()
        fake_gd.list_chats.return_value = {"chats": []}
        fake_gd.new_chat.return_value = {"ok": True, "submitted": True}

        with mock.patch.object(swarm_board, "_import_gemini_desktop", return_value=fake_gd):
            no_respawn = swarm_board.followup_worker(
                sid, "writer", "Fix typo", auto_respawn=False, root=self.root
            )
            self.assertFalse(no_respawn["ok"])
            self.assertFalse(no_respawn["reused_chat"])

            with_respawn = swarm_board.followup_worker(
                sid, "writer", "Fix typo", auto_respawn=True, dry_run=True, root=self.root
            )
            self.assertTrue(with_respawn["ok"])
            self.assertTrue(with_respawn["respawned"])

    def test_dispatch_coordinator_prompt_launches_then_reuses(self):
        sid = swarm_board.create_swarm("Web Launch", root=self.root)["swarm_id"]
        fake_gd = mock.MagicMock()
        fake_gd.list_chats.side_effect = [
            {"chats": [{"name": "Old"}]},
            {"chats": [{"name": "Koordinator Web Launch"}, {"name": "Old"}]},
        ]
        fake_gd.new_chat.return_value = {"ok": True, "submitted": True}
        fake_gd.send_prompt.return_value = {"ok": True, "submitted": True}

        with mock.patch.object(swarm_board, "_import_gemini_desktop", return_value=fake_gd), \
             mock.patch.object(swarm_board.time, "sleep", return_value=None):
            r1 = swarm_board.dispatch_coordinator_prompt(
                sid, "Buatkan saya web portofolio", dry_run=False, capture_title_timeout=2.0, root=self.root
            )
            self.assertTrue(r1["ok"])
            self.assertTrue(r1["launched_coordinator"])
            self.assertFalse(r1["reused_chat"])
            self.assertEqual(r1["chat_title"], "Koordinator Web Launch")
            sent_prompt = fake_gd.new_chat.call_args.kwargs["prompt"]
            self.assertIn("[SWARM COORDINATOR BRIEF]", sent_prompt)
            self.assertIn("agy_swarm_spawn", sent_prompt)
            self.assertEqual(fake_gd.new_chat.call_args.kwargs["mode"], "task")

            r2 = swarm_board.dispatch_coordinator_prompt(
                sid, "Ubah warna header jadi biru", dry_run=False, root=self.root
            )
            self.assertTrue(r2["ok"])
            self.assertTrue(r2["reused_chat"])
            self.assertEqual(r2["chat_title"], "Koordinator Web Launch")
            fake_gd.send_prompt.assert_called_once()

    def test_worker_tasks_update_and_autosync(self):
        sid = swarm_board.create_swarm("Tasks Test", root=self.root)["swarm_id"]
        swarm_board.join_swarm(sid, "writer", role="writer", root=self.root)

        res = swarm_board.update_worker_tasks(
            sid,
            "writer",
            tasks=[
                {"title": "Read skill", "status": "done"},
                {"title": "Edit app.css", "status": "in_progress"},
                "Run tests",
            ],
            root=self.root,
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["progress"], {"done": 1, "total": 3})
        self.assertEqual(res["current_task"], "Edit app.css")

        # Lock auto-updates current_task
        target = str(self.root / "hero.tsx")
        swarm_board.acquire_lock(sid, "writer", target, root=self.root)
        st_locked = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st_locked["members"]["writer"]["current_task"], "Mengedit hero.tsx")

        # Unlock reverts to active in_progress task
        swarm_board.release_lock(sid, "writer", target, root=self.root)
        st_unlocked = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st_unlocked["members"]["writer"]["current_task"], "Edit app.css")

        # [done] auto-completes all remaining tasks
        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            swarm_board.post_message(sid, "writer", "@coordinator [done] all set", root=self.root)
        st_done = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st_done["members"]["writer"]["progress"], {"done": 3, "total": 3})
        self.assertEqual(st_done["members"]["writer"]["current_task"], "Selesai")

        # [blocker] updates current_task
        swarm_board.join_swarm(sid, "verifier", role="verifier", root=self.root)
        with mock.patch.object(swarm_board, "_maybe_notify", return_value={"ok": True}):
            swarm_board.post_message(
                sid, "verifier", "@coordinator [blocker] port 5173 occupied", root=self.root
            )
        st_blk = swarm_board.get_status(sid, root=self.root)
        self.assertEqual(st_blk["members"]["verifier"]["current_task"], "port 5173 occupied")


if __name__ == "__main__":
    unittest.main()
