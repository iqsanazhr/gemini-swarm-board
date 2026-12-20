import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from click.testing import CliRunner

from cli_anything.gemini_desktop.gemini_desktop_cli import cli
from cli_anything.gemini_desktop.utils import app_locator, uia_driver


class TestAppLocator(unittest.TestCase):
    def test_parse_version_tuple(self):
        self.assertEqual(app_locator.parse_version_tuple("1.28.1"), (1, 28, 1))
        self.assertGreater(
            app_locator.parse_version_tuple("1.29.2"),
            app_locator.parse_version_tuple("1.27.4"),
        )
        self.assertGreater(
            app_locator.parse_version_tuple("1.10.0"),
            app_locator.parse_version_tuple("1.9.9"),
        )

    def test_find_latest_gemini_exe_picks_newest_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for ver in ("1.9.9", "1.27.4", "1.29.2", "1.28.1"):
                d = root / f"app-{ver}"
                d.mkdir()
                (d / "Gemini.exe").write_bytes(b"stub")
            (root / "app-9.9.9").mkdir()  # no Gemini.exe inside

            best_ver, best_exe = app_locator.find_latest_gemini_exe(root=root)
            self.assertEqual(best_ver, "1.29.2")
            self.assertEqual(best_exe, root / "app-1.29.2" / "Gemini.exe")


class TestUIASelectors(unittest.TestCase):
    def test_filter_chat_titles_excludes_id_and_en_nav(self):
        raw = [
            {"name": "Percakapan baru", "top": 10},
            {"name": "Gemini - percakapan baru", "top": 10},
            {"name": "Koleksi", "top": 20},
            {"name": "New chat", "top": 30},
            {"name": "Library", "top": 40},
            {"name": "Opsi lainnya untuk Update AGY 2.42", "top": 50},
            {"name": "More options for My Chat", "top": 60},
            {"name": "Update AGY 2.42", "top": 70},
            {"name": "Update AGY 2.42", "top": 70},  # duplicate
            {"name": "cek koneksi @LocalMCP @bridge-mcp-agy", "top": 90},
        ]
        chats = uia_driver.filter_chat_titles(raw)
        self.assertEqual(
            [c["name"] for c in chats],
            ["Update AGY 2.42", "cek koneksi @LocalMCP @bridge-mcp-agy"],
        )

    def test_filter_chat_titles_substring(self):
        raw = [
            {"name": "Update AGY 2.42", "top": 10},
            {"name": "Aroma Heaven Scent", "top": 20},
        ]
        chats = uia_driver.filter_chat_titles(raw, filter_text="agy")
        self.assertEqual(len(chats), 1)
        self.assertEqual(chats[0]["name"], "Update AGY 2.42")

    def test_match_chat_entry_exact_substring_ambiguous_missing(self):
        chats = [
            {"name": "Proker KKN Informatika", "top": 10},
            {"name": "Proker KKN Informatika", "top": 20},
            {"name": "Update AGY 2.42", "top": 30},
            {"name": "Update AGY 2.42 Patch", "top": 40},
        ]
        # Exact match wins even when another title starts with the same string
        chosen = uia_driver.match_chat_entry(chats, "update agy 2.42")
        self.assertEqual(chosen["name"], "Update AGY 2.42")

        # Ambiguous match raises ValueError
        with self.assertRaises(ValueError):
            uia_driver.match_chat_entry(chats, "Proker KKN")

        # Missing match raises LookupError
        with self.assertRaises(LookupError):
            uia_driver.match_chat_entry(chats, "Does Not Exist")


class TestAutoGhost(unittest.TestCase):
    def test_auto_ghost_default_persist_and_ensure(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / "settings.json"
            with mock.patch.object(uia_driver, "_SETTINGS_FILE", settings):
                self.assertTrue(uia_driver.get_auto_ghost())  # default ON
                uia_driver.set_auto_ghost(False)
                self.assertFalse(uia_driver.get_auto_ghost())
                uia_driver.set_auto_ghost(True)
                self.assertTrue(uia_driver.get_auto_ghost())

                # ensure_auto_ghost hides a visible window when preference is ON
                with mock.patch.object(uia_driver, "is_ghost_mode", return_value=False), \
                     mock.patch.object(uia_driver, "set_ghost_mode") as sg:
                    self.assertTrue(uia_driver.ensure_auto_ghost(1234))
                    sg.assert_called_once_with(1234, True)

                # ...and leaves it alone when preference is OFF
                uia_driver.set_auto_ghost(False)
                with mock.patch.object(uia_driver, "is_ghost_mode", return_value=False), \
                     mock.patch.object(uia_driver, "set_ghost_mode") as sg:
                    self.assertFalse(uia_driver.ensure_auto_ghost(1234))
                    sg.assert_not_called()


class TestCLISurface(unittest.TestCase):
    def test_status_json_contract(self):
        fake = {
            "ok": True,
            "runtime": {
                "installed_version": "1.29.2",
                "exe_path": "C:\\Gemini.exe",
                "running": True,
                "process_count": 6,
                "main_pid": 1234,
                "pids": [1234],
                "has_a11y_flag": True,
            },
            "ui": {
                "window_found": True,
                "hwnd": 999,
                "web_area_ready": True,
                "descendant_count": 163,
                "has_new_chat": True,
                "has_prompt_edit": True,
                "chat_count": 20,
            },
            "ready_for_automation": True,
        }
        runner = CliRunner()
        with mock.patch("cli_anything.gemini_desktop.core.desktop.get_status", return_value=fake):
            result = runner.invoke(cli, ["--json", "status"])
        self.assertEqual(result.exit_code, 0)
        data = json.loads(result.output)
        self.assertTrue(data["ok"])
        self.assertEqual(data["runtime"]["installed_version"], "1.29.2")
        self.assertTrue(data["ready_for_automation"])

    def test_error_returns_nonzero_json(self):
        runner = CliRunner()
        with mock.patch(
            "cli_anything.gemini_desktop.core.desktop.list_chats",
            side_effect=RuntimeError("Gemini Desktop is not running"),
        ):
            result = runner.invoke(cli, ["--json", "chats"])
        self.assertNotEqual(result.exit_code, 0)
        data = json.loads(result.output)
        self.assertFalse(data["ok"])
        self.assertIn("not running", data["error"])


if __name__ == "__main__":
    unittest.main()
