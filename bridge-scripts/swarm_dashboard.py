#!/usr/bin/env python3
"""Local Live Swarm Board Dashboard (MacBook / Apple HIG Edition).

Binds strictly to 127.0.0.1 (never exposed to ngrok/internet).
Uses only Python standard library + swarm_board.py.
"""

from __future__ import annotations

import argparse
import importlib
import json
import socket
import sys
import time
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import swarm_board  # noqa: E402
import swarm_dashboard_ui  # noqa: E402

_UI_FILE = SCRIPT_DIR / "swarm_dashboard_ui.py"
_UI_MTIME_NS = _UI_FILE.stat().st_mtime_ns if _UI_FILE.exists() else 0


def _get_dashboard_html() -> str:
    """Return latest DASHBOARD_HTML, auto-reloading if swarm_dashboard_ui.py changed."""
    global _UI_MTIME_NS
    try:
        cur_mtime = _UI_FILE.stat().st_mtime_ns
        if cur_mtime != _UI_MTIME_NS:
            importlib.reload(swarm_dashboard_ui)
            _UI_MTIME_NS = cur_mtime
    except OSError:
        pass
    return swarm_dashboard_ui.DASHBOARD_HTML

AVATAR_DIR = SCRIPT_DIR / "assets" / "avatars"
ALLOWED_AVATARS = frozenset(
    {"coordinator.png", "writer.png", "verifier.png", "researcher.png", "blocked.png"}
)


def _find_free_port(start_port: int = 8765, host: str = "127.0.0.1") -> int:
    for p in range(start_port, start_port + 40):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, p))
                return p
            except OSError:
                continue
    raise RuntimeError(f"No free port found starting at {start_port}")


def _build_snapshot(swarm_id: str, root: Path | None = None) -> dict[str, Any]:
    st = swarm_board.get_status(swarm_id, root=root)
    rd = swarm_board.read_board(swarm_id, since=0, channel="*", root=root)
    return {
        "ok": True,
        "swarm": st["swarm"],
        "last_seq": rd["last_seq"],
        "message_count": rd["count"],
        "members": st["members"],
        "locks": st["locks"],
        "messages": rd["messages"],
    }


def _dir_signature(swarm_dir: Path | None, root: Path) -> str:
    parts: list[str] = []
    if root.exists():
        try:
            parts.append(f"root:{len(list(root.iterdir()))}")
        except OSError:
            pass
    if swarm_dir and swarm_dir.exists():
        for fn in ("swarm.json", "members.json", "locks.json", "board.jsonl"):
            fp = swarm_dir / fn
            try:
                st = fp.stat()
                parts.append(f"{fn}:{st.st_mtime_ns}:{st.st_size}")
            except OSError:
                parts.append(f"{fn}:0")
    return "|".join(parts)


def make_handler(swarm_root: Path | None = None):
    effective_root = swarm_root or swarm_board.SWARM_ROOT

    class SwarmDashboardHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return  # keep console clean

        def _send_json(self, status: int, payload: Any) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict[str, Any]:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return {}
            if length <= 0 or length > 262_144:
                return {}
            raw = self.rfile.read(length)
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            if path in ("/", "/index.html"):
                body = _get_dashboard_html().encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return

            if path.startswith("/assets/avatars/"):
                fname = path[len("/assets/avatars/") :]
                if fname not in ALLOWED_AVATARS:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Avatar not found"})
                    return
                fpath = AVATAR_DIR / fname
                if not fpath.is_file():
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Asset missing"})
                    return
                data = fpath.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "public, max-age=3600")
                self.end_headers()
                self.wfile.write(data)
                return

            if path == "/api/file-preview":
                import subprocess

                qs = urllib.parse.parse_qs(parsed.query)
                raw_path = (qs.get("path") or [""])[0].strip()
                if not raw_path:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "path is required"})
                    return
                target = Path(raw_path).expanduser().resolve()
                if not target.is_file():
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "File not found"})
                    return
                mode = "content"
                content = ""
                try:
                    diff_proc = subprocess.run(
                        ["git", "-C", str(target.parent), "diff", "--", str(target)],
                        capture_output=True,
                        text=True,
                        timeout=6,
                    )
                    if diff_proc.returncode == 0 and (diff_proc.stdout or "").strip():
                        mode = "diff"
                        content = diff_proc.stdout[:16000]
                except Exception:
                    pass
                if not content:
                    try:
                        content = target.read_text(encoding="utf-8", errors="replace")[:16000]
                    except Exception as exc:
                        self._send_json(HTTPStatus.OK, {"ok": False, "error": str(exc)})
                        return
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "path": str(target), "name": target.name, "mode": mode, "content": content},
                )
                return

            if path == "/api/swarms":
                self._send_json(HTTPStatus.OK, swarm_board.list_swarms(root=effective_root))
                return

            if path.startswith("/api/swarms/"):
                sid = urllib.parse.unquote(path[len("/api/swarms/") :])
                try:
                    snap = _build_snapshot(sid, root=effective_root)
                    self._send_json(HTTPStatus.OK, snap)
                except ValueError:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Invalid swarm_id"})
                except FileNotFoundError:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Swarm not found"})
                return

            if path == "/api/events":
                qs = urllib.parse.parse_qs(parsed.query)
                sid = (qs.get("swarm_id") or [""])[0].strip()
                sdir = None
                if sid:
                    try:
                        sdir = swarm_board.get_swarm_dir(sid, root=effective_root)
                    except ValueError:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Invalid swarm_id"})
                        return

                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()

                last_sig = ""
                try:
                    while True:
                        sig = _dir_signature(sdir, effective_root)
                        if sig != last_sig:
                            last_sig = sig
                            payload: dict[str, Any] = {
                                "swarms": swarm_board.list_swarms(root=effective_root).get("swarms", [])
                            }
                            if sid and sdir and (sdir / "swarm.json").exists():
                                payload["snapshot"] = _build_snapshot(sid, root=effective_root)
                            msg = f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")
                            self.wfile.write(msg)
                            self.wfile.flush()
                        else:
                            self.wfile.write(b": keepalive\n\n")
                            self.wfile.flush()
                        time.sleep(0.45)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                    return

            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            if path == "/api/file-preview":
                import subprocess

                qs = urllib.parse.parse_qs(parsed.query)
                raw_path = (qs.get("path") or [""])[0].strip()
                if not raw_path:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "path is required"})
                    return
                target = Path(raw_path).expanduser().resolve()
                if not target.is_file():
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "File not found"})
                    return
                mode = "content"
                content = ""
                try:
                    diff_proc = subprocess.run(
                        ["git", "-C", str(target.parent), "diff", "--", str(target)],
                        capture_output=True,
                        text=True,
                        timeout=6,
                    )
                    if diff_proc.returncode == 0 and (diff_proc.stdout or "").strip():
                        mode = "diff"
                        content = diff_proc.stdout[:16000]
                except Exception:
                    pass
                if not content:
                    try:
                        content = target.read_text(encoding="utf-8", errors="replace")[:16000]
                    except Exception as exc:
                        self._send_json(HTTPStatus.OK, {"ok": False, "error": str(exc)})
                        return
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "path": str(target), "name": target.name, "mode": mode, "content": content},
                )
                return

            if path == "/api/swarms":
                try:
                    body = self._read_json_body()
                    title = str(body.get("title") or "").strip() or "New Swarm"
                    res = swarm_board.create_swarm(title=title, root=effective_root)
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path.startswith("/api/swarms/") and path.endswith("/archive"):
                raw_sid = path[len("/api/swarms/") : -len("/archive")]
                sid = urllib.parse.unquote(raw_sid)
                try:
                    body = self._read_json_body()
                    archived = bool(body.get("archived", True))
                    res = swarm_board.archive_swarm(sid, archived=archived, root=effective_root)
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                except FileNotFoundError:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Swarm not found"})
                return

            if path.startswith("/api/swarms/") and path.endswith("/delete"):
                raw_sid = path[len("/api/swarms/") : -len("/delete")]
                sid = urllib.parse.unquote(raw_sid)
                try:
                    res = swarm_board.delete_swarm(sid, root=effective_root)
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path.startswith("/api/swarms/") and path.endswith("/post"):
                raw_sid = path[len("/api/swarms/") : -len("/post")]
                sid = urllib.parse.unquote(raw_sid)
                try:
                    body = self._read_json_body()
                    send_to_desktop = bool(body.get("send_to_desktop", False))
                    if send_to_desktop:
                        res = swarm_board.dispatch_coordinator_prompt(
                            swarm_id=sid,
                            message=str(body.get("text") or ""),
                            channel=str(body.get("channel") or "main"),
                            mode=str(body.get("mode") or "task"),
                            dry_run=bool(body.get("dry_run", False)),
                            root=effective_root,
                        )
                    else:
                        res = swarm_board.post_message(
                            swarm_id=sid,
                            sender=str(body.get("sender") or "coordinator"),
                            text=str(body.get("text") or ""),
                            channel=str(body.get("channel") or "main"),
                            root=effective_root,
                        )
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                except FileNotFoundError:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Swarm not found"})
                return

            if path == "/api/desktop/switch":
                try:
                    body = self._read_json_body()
                    title = str(body.get("title") or "").strip()
                    if not title:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "title is required"})
                        return
                    gd = swarm_board._import_gemini_desktop()
                    res = gd.switch_chat(title=title)
                    self._send_json(HTTPStatus.OK, res)
                except Exception as exc:
                    self._send_json(HTTPStatus.OK, {"ok": False, "error": str(exc)})
                return

            if path == "/api/desktop/ghost":
                try:
                    body = self._read_json_body()
                    enabled = body.get("enabled", None)
                    if enabled is not None:
                        enabled = bool(enabled)
                    gd = swarm_board._import_gemini_desktop()
                    res = gd.set_ghost_mode(enabled=enabled)
                    self._send_json(HTTPStatus.OK, res)
                except Exception as exc:
                    self._send_json(HTTPStatus.OK, {"ok": False, "error": str(exc)})
                return

            if path == "/api/desktop/focus":
                try:
                    gd = swarm_board._import_gemini_desktop()
                    from cli_anything.gemini_desktop.utils import app_locator, uia_driver
                    import uiautomation as auto

                    rt = app_locator.get_runtime_info()
                    if not rt["running"]:
                        gd.launch_desktop(force_restart=False, wait_ready=False)
                        self._send_json(HTTPStatus.OK, {"ok": True, "action": "launched"})
                        return
                    with auto.UIAutomationInitializerInThread():
                        win = uia_driver.find_main_window(pids=rt["pids"], timeout=3.0)
                        if win is None:
                            self._send_json(HTTPStatus.OK, {"ok": False, "error": "Jendela Gemini tidak ditemukan"})
                            return
                        uia_driver._bring_to_front(win)
                        # User explicitly wants to see Gemini: disable auto-hide until they click "Sembunyikan"
                        uia_driver.set_auto_ghost(False)
                    self._send_json(HTTPStatus.OK, {"ok": True, "action": "focused", "auto_ghost": False})
                except Exception as exc:
                    self._send_json(HTTPStatus.OK, {"ok": False, "error": str(exc)})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Not found"})

    return SwarmDashboardHandler


def serve_dashboard(host: str = "127.0.0.1", port: int = 8765, open_browser: bool = False) -> None:
    chosen = port
    try:
        server = ThreadingHTTPServer((host, chosen), make_handler())
    except OSError:
        chosen = _find_free_port(port + 1, host=host)
        server = ThreadingHTTPServer((host, chosen), make_handler())

    url = f"http://{host}:{chosen}"
    print(f"Gemini Swarm Board running at {url} (loopback only)")
    if open_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Gemini Swarm Board Local Dashboard")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="Open browser automatically")
    args = parser.parse_args()
    serve_dashboard(host=args.host, port=args.port, open_browser=args.open)


if __name__ == "__main__":
    main()
