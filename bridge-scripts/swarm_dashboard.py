#!/usr/bin/env python3
"""Local Live Swarm Board Dashboard (MacBook / Apple HIG Edition).

Binds strictly to 127.0.0.1 (never exposed to ngrok/internet).
Uses only Python standard library + swarm_board.py.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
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
import swarm_harness_api  # noqa: E402

_TERMINAL_MGR = swarm_harness_api.TerminalManager()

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
    {
        "coordinator.png",
        "writer.png",
        "verifier.png",
        "researcher.png",
        "blocked.png",
        "coordinator.svg",
        "writer.svg",
        "verifier.svg",
        "researcher.svg",
        "blocked.svg",
        "user.svg",
    }
)
SETTINGS_FILE = Path.home() / ".gemini" / "antigravity" / "scratch" / "gemini-desktop-swarm-settings.json"
ACTIVE_SESSIONS_FILE = SCRIPT_DIR / "active_sessions.json"
BRIDGE_MANAGER_FILE = SCRIPT_DIR / "bridge_manager.py"

DEFAULT_SETTINGS: dict[str, Any] = {
    "auto_ghost": False,
    "auto_start_omni": True,
    "auto_start_bridge": True,
    "gateway_url": "http://127.0.0.1:8081",
    "default_worker_mode": "web2api",
    "default_model": "",
    "thinking_level": "medium",
    "max_steps": 12,
    "step_delay_sec": 2.0,
    "max_concurrent_workers": 2,
}


def _read_settings() -> dict[str, Any]:
    out = dict(DEFAULT_SETTINGS)
    if SETTINGS_FILE.is_file():
        try:
            loaded = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                out.update(loaded)
        except Exception:
            pass
    return out


def _save_settings(patch: dict[str, Any]) -> dict[str, Any]:
    cur = _read_settings()
    for k in DEFAULT_SETTINGS:
        if k in patch:
            cur[k] = patch[k]
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(cur, indent=2, ensure_ascii=False), encoding="utf-8")
    return cur


def _port_open(port: int, host: str = "127.0.0.1", timeout: float = 0.25) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        try:
            s.connect((host, int(port)))
            return True
        except OSError:
            return False


def _get_services_status() -> dict[str, Any]:
    import web2api_worker

    s = _read_settings()
    gw = web2api_worker.check_gateway_health(base_url=str(s.get("gateway_url") or ""))
    bridge_session: dict[str, Any] = {}
    if ACTIVE_SESSIONS_FILE.is_file():
        try:
            data = json.loads(ACTIVE_SESSIONS_FILE.read_text(encoding="utf-8"))
            bridge_session = data.get("agy") or {}
        except Exception:
            pass
    bridge_port = int(bridge_session.get("port") or 8085)
    bridge_online = _port_open(bridge_port)
    return {
        "ok": True,
        "swarm_board": {"online": True, "url": "http://127.0.0.1:8765"},
        "gemini_omni": gw,
        "agy_bridge": {
            "online": bridge_online,
            "port": bridge_port,
            "mcp_url": bridge_session.get("mcp_url") if bridge_online else None,
            "public_url": bridge_session.get("public_url") if bridge_online else None,
            "gateway_pid": bridge_session.get("gateway_pid") if bridge_online else None,
        },
        "settings": s,
    }


def _omni_admin_request(
    method: str,
    api_path: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 5,
) -> tuple[bool, int, Any]:
    """Call local gemini-omni Admin API (127.0.0.1:8768) reading admin-token.txt server-side only."""
    admin_url = (os.environ.get("GEMINI_OMNI_ADMIN_URL") or "http://127.0.0.1:8768").rstrip("/")
    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    token_path = Path(local_app) / "GeminiOmni" / "admin-token.txt"
    token = token_path.read_text(encoding="utf-8").strip() if token_path.is_file() else ""
    if not token:
        return False, 0, {"error": "admin-token.txt tidak ditemukan"}
    headers = {"Accept": "application/json", "X-Admin-Token": token}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(f"{admin_url}{api_path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return True, resp.status, json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"error": raw or str(exc)}
        return False, exc.code, body
    except Exception as exc:
        return False, 0, {"error": str(exc)}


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
                ctype = "image/svg+xml; charset=utf-8" if fname.endswith(".svg") else "image/png"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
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
                    _NO_WINDOW = 0x08000000 if os.name == "nt" else 0
                    diff_proc = subprocess.run(
                        ["git", "-C", str(target.parent), "diff", "--", str(target)],
                        capture_output=True,
                        text=True,
                        timeout=6,
                        creationflags=_NO_WINDOW,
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

            if path == "/api/settings":
                self._send_json(HTTPStatus.OK, {"ok": True, "settings": _read_settings()})
                return

            if path == "/api/services/status":
                self._send_json(HTTPStatus.OK, _get_services_status())
                return

            if path == "/api/omni/accounts":
                ok, status, data = _omni_admin_request("GET", "/api/accounts")
                if not ok:
                    self._send_json(HTTPStatus.OK, {"ok": False, "accounts": [], "error": data.get("error", f"HTTP {status}")})
                    return
                accounts = data.get("accounts") if isinstance(data, dict) else data
                acc_list = accounts if isinstance(accounts, list) else []
                # Merge realtime_quota from /api/usage (5h & weekly quotas synced by gemini-omni)
                u_ok, _, u_data = _omni_admin_request("GET", "/api/usage?range=24h")
                if u_ok and isinstance(u_data, dict):
                    qmap = {
                        str(a.get("account_id")): a.get("realtime_quota")
                        for a in (u_data.get("accounts") or [])
                        if isinstance(a, dict) and a.get("account_id")
                    }
                    for acc in acc_list:
                        if isinstance(acc, dict) and acc.get("id") in qmap:
                            acc["realtime_quota"] = qmap[acc["id"]]
                self._send_json(HTTPStatus.OK, {"ok": True, "accounts": acc_list})
                return

            if path == "/api/omni/plugins":
                ok, code, data = _omni_admin_request("GET", "/api/plugins", timeout=6)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data if isinstance(data, dict) else {"ok": ok, "plugins": data})
                return

            if path == "/api/omni/skills":
                qs = urllib.parse.parse_qs(parsed.query)
                q = (qs.get("q") or [""])[0].strip()
                q_enc = urllib.parse.quote(q, safe="")
                ok, code, data = _omni_admin_request("GET", f"/api/skills/search?q={q_enc}", timeout=6)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data if isinstance(data, dict) else {"ok": ok, "skills": data})
                return

            if path.startswith("/api/omni/skills/"):
                sname = urllib.parse.unquote(path[len("/api/omni/skills/") :]).strip()
                ok, code, data = _omni_admin_request("GET", f"/api/skills/{urllib.parse.quote(sname, safe='')}", timeout=6)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data)
                return

            if path == "/api/omni/jobs":
                ok, code, data = _omni_admin_request("GET", "/api/jobs", timeout=5)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data if isinstance(data, dict) else {"ok": ok, "jobs": data})
                return

            if path == "/api/omni/undo":
                ok, code, data = _omni_admin_request("GET", "/api/undo", timeout=5)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data if isinstance(data, dict) else {"ok": ok, "snapshots": data})
                return

            if path == "/api/workspace/tree":
                qs = urllib.parse.parse_qs(parsed.query)
                sid = (qs.get("swarm_id") or [""])[0].strip()
                sub = (qs.get("sub") or [""])[0].strip()
                ws = swarm_harness_api.resolve_workspace_dir(sid, root=effective_root)
                if not ws:
                    self._send_json(HTTPStatus.OK, {"ok": True, "workspace": "", "entries": [], "note": "Belum ada workspace dipilih"})
                    return
                try:
                    self._send_json(HTTPStatus.OK, swarm_harness_api.list_workspace_tree(ws, sub))
                except PermissionError as exc:
                    self._send_json(HTTPStatus.FORBIDDEN, {"ok": False, "error": str(exc)})
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path == "/api/workspace/file":
                qs = urllib.parse.parse_qs(parsed.query)
                sid = (qs.get("swarm_id") or [""])[0].strip()
                rel = (qs.get("path") or [""])[0].strip()
                ws = swarm_harness_api.resolve_workspace_dir(sid, root=effective_root)
                if not ws:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Workspace belum diatur"})
                    return
                try:
                    self._send_json(HTTPStatus.OK, swarm_harness_api.read_workspace_file(ws, rel))
                except PermissionError as exc:
                    self._send_json(HTTPStatus.FORBIDDEN, {"ok": False, "error": str(exc)})
                except FileNotFoundError as exc:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": str(exc)})
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path == "/api/workspace/git-status":
                qs = urllib.parse.parse_qs(parsed.query)
                sid = (qs.get("swarm_id") or [""])[0].strip()
                ws = swarm_harness_api.resolve_workspace_dir(sid, root=effective_root)
                if not ws:
                    self._send_json(HTTPStatus.OK, {"ok": True, "is_git": False, "workspace": "", "files": [], "note": "Pilih folder workspace dulu"})
                    return
                self._send_json(HTTPStatus.OK, swarm_harness_api.git_status(ws))
                return

            if path == "/api/workspace/git-diff":
                qs = urllib.parse.parse_qs(parsed.query)
                sid = (qs.get("swarm_id") or [""])[0].strip()
                rel = (qs.get("path") or [""])[0].strip()
                ws = swarm_harness_api.resolve_workspace_dir(sid, root=effective_root)
                if not ws:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Workspace belum diatur"})
                    return
                try:
                    self._send_json(HTTPStatus.OK, swarm_harness_api.git_diff(ws, rel))
                except PermissionError as exc:
                    self._send_json(HTTPStatus.FORBIDDEN, {"ok": False, "error": str(exc)})
                return

            if path == "/api/terminal/sessions":
                qs = urllib.parse.parse_qs(parsed.query)
                sid = (qs.get("swarm_id") or [""])[0].strip()
                self._send_json(HTTPStatus.OK, {"ok": True, "sessions": _TERMINAL_MGR.list_sessions(sid)})
                return

            if path == "/api/automations":
                self._send_json(HTTPStatus.OK, {"ok": True, "automations": swarm_harness_api.list_automations(root=effective_root)})
                return

            if path == "/api/gateway/status":
                try:
                    import web2api_worker

                    res = web2api_worker.check_gateway_health()
                    self._send_json(HTTPStatus.OK, res)
                except Exception as exc:
                    self._send_json(HTTPStatus.OK, {"ok": False, "online": False, "error": str(exc)})
                return

            if path == "/api/swarms":
                self._send_json(HTTPStatus.OK, swarm_board.list_swarms(root=effective_root))
                return

            if path.startswith("/api/swarms/") and "/workers/" in path and path.endswith("/session"):
                rest = path[len("/api/swarms/") : -len("/session")]
                parts = rest.split("/workers/", 1)
                if len(parts) == 2:
                    sid = urllib.parse.unquote(parts[0])
                    wname = urllib.parse.unquote(parts[1])
                    try:
                        import web2api_worker

                        sp = web2api_worker.session_path(sid, wname, root=effective_root)
                        if not sp.is_file():
                            self._send_json(
                                HTTPStatus.OK,
                                {"ok": True, "swarm_id": sid, "worker": wname, "exists": False, "messages": [], "meta": {}},
                            )
                            return
                        data = json.loads(sp.read_text(encoding="utf-8"))
                        self._send_json(
                            HTTPStatus.OK,
                            {
                                "ok": True,
                                "swarm_id": sid,
                                "worker": wname,
                                "exists": True,
                                "updated_at": data.get("updated_at"),
                                "meta": data.get("meta") or {},
                                "messages": data.get("messages") or [],
                            },
                        )
                    except ValueError as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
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
                    _NO_WINDOW = 0x08000000 if os.name == "nt" else 0
                    diff_proc = subprocess.run(
                        ["git", "-C", str(target.parent), "diff", "--", str(target)],
                        capture_output=True,
                        text=True,
                        timeout=6,
                        creationflags=_NO_WINDOW,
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
                    ws_dir = str(body.get("workspace_dir") or "").strip()
                    res = swarm_board.create_swarm(title=title, workspace_dir=ws_dir, root=effective_root)
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path.startswith("/api/swarms/") and path.endswith("/pin"):
                raw_sid = path[len("/api/swarms/") : -len("/pin")]
                sid = urllib.parse.unquote(raw_sid)
                try:
                    body = self._read_json_body()
                    pinned = bool(body.get("pinned", True))
                    res = swarm_board.pin_swarm(sid, pinned=pinned, root=effective_root)
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                except FileNotFoundError:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Swarm not found"})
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

            if path == "/api/settings":
                body = self._read_json_body()
                saved = _save_settings(body)
                self._send_json(HTTPStatus.OK, {"ok": True, "settings": saved})
                return

            if path == "/api/services/bridge":
                import subprocess

                body = self._read_json_body()
                act = str(body.get("action") or "start").strip().lower()
                if act not in ("start", "stop"):
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Invalid action"})
                    return
                if not BRIDGE_MANAGER_FILE.is_file():
                    self._send_json(HTTPStatus.OK, {"ok": False, "error": "bridge_manager.py missing"})
                    return
                if act == "start":
                    flags = (0x08000000 | 0x00000200) if os.name == "nt" else 0
                    subprocess.Popen(
                        [sys.executable, str(BRIDGE_MANAGER_FILE), "start", "agy"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        stdin=subprocess.DEVNULL,
                        creationflags=flags,
                        close_fds=(os.name != "nt"),
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "action": "starting"})
                else:
                    proc = subprocess.run(
                        [sys.executable, str(BRIDGE_MANAGER_FILE), "stop", "agy"],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        creationflags=(0x08000000 if os.name == "nt" else 0),
                    )
                    self._send_json(HTTPStatus.OK, {"ok": proc.returncode == 0, "action": "stopped"})
                return

            if path == "/api/services/omni":
                import subprocess

                body = self._read_json_body()
                act = str(body.get("action") or "start").strip().lower()
                local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
                omni_dir = Path(local_app) / "GeminiOmni"
                omni_exe = omni_dir / "gemini-omni.exe"
                if act == "start":
                    if not omni_exe.is_file():
                        self._send_json(HTTPStatus.OK, {"ok": False, "error": "gemini-omni.exe tidak ditemukan"})
                        return
                    flags = (0x08000000 | 0x00000200) if os.name == "nt" else 0
                    subprocess.Popen(
                        [str(omni_exe), "serve", "--data-dir", str(omni_dir)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        stdin=subprocess.DEVNULL,
                        creationflags=flags,
                        close_fds=(os.name != "nt"),
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "action": "starting"})
                else:
                    subprocess.run(
                        ["taskkill", "/F", "/IM", "gemini-omni.exe"],
                        capture_output=True,
                        text=True,
                        check=False,
                        creationflags=(0x08000000 if os.name == "nt" else 0),
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "action": "stopped"})
                return

            if path.startswith("/api/omni/accounts/") and path.endswith("/patch"):
                aid = urllib.parse.unquote(path[len("/api/omni/accounts/") : -len("/patch")])
                body = self._read_json_body()
                ok, status, data = _omni_admin_request("PATCH", f"/api/accounts/{urllib.parse.quote(aid)}", body)
                self._send_json(HTTPStatus.OK, {"ok": ok, "status": status, "data": data})
                return

            if path.startswith("/api/omni/accounts/") and path.endswith("/delete"):
                aid = urllib.parse.unquote(path[len("/api/omni/accounts/") : -len("/delete")])
                ok, status, data = _omni_admin_request("DELETE", f"/api/accounts/{urllib.parse.quote(aid)}")
                self._send_json(HTTPStatus.OK, {"ok": ok, "status": status, "data": data})
                return

            if path.startswith("/api/swarms/") and "/workers/" in path and path.endswith("/stop"):
                rest = path[len("/api/swarms/") : -len("/stop")]
                parts = rest.split("/workers/", 1)
                if len(parts) == 2:
                    sid = urllib.parse.unquote(parts[0])
                    wname = urllib.parse.unquote(parts[1])
                    try:
                        res = swarm_board.stop_worker(sid, wname, root=effective_root)
                        self._send_json(HTTPStatus.OK, res)
                    except (ValueError, LookupError) as exc:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                    except FileNotFoundError:
                        self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Swarm not found"})
                    return

            if path.startswith("/api/swarms/") and path.endswith("/spawn"):
                raw_sid = path[len("/api/swarms/") : -len("/spawn")]
                sid = urllib.parse.unquote(raw_sid)
                try:
                    body = self._read_json_body()
                    res = swarm_board.spawn_worker_chat(
                        swarm_id=sid,
                        name=str(body.get("name") or "worker"),
                        role=str(body.get("role") or "worker"),
                        brief=str(body.get("brief") or body.get("text") or ""),
                        mode=str(body.get("mode") or "web2api"),
                        workspace=str(body.get("workspace") or "inherit"),
                        repo_path=str(body.get("repo_path") or ""),
                        model=str(body.get("model") or ""),
                        account_id=str(body.get("account_id") or ""),
                        max_steps=int(body.get("max_steps") or 12),
                        dry_run=bool(body.get("dry_run", False)),
                        root=effective_root,
                    )
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                except FileNotFoundError:
                    self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Swarm not found"})
                return

            if path.startswith("/api/swarms/") and path.endswith("/post"):
                raw_sid = path[len("/api/swarms/") : -len("/post")]
                sid = urllib.parse.unquote(raw_sid)
                try:
                    body = self._read_json_body()
                    send_to_desktop = bool(body.get("send_to_desktop") or body.get("auto_dispatch"))
                    if send_to_desktop:
                        cfg = _read_settings()
                        eff_mode = str(body.get("mode") or cfg.get("default_worker_mode") or "web2api")
                        eff_model = str(body.get("model") or cfg.get("default_model") or "")
                        eff_think = str(body.get("thinking_level") or cfg.get("thinking_level") or "")
                        eff_steps = int(body.get("max_steps") or cfg.get("max_steps") or 12)
                        res = swarm_board.dispatch_coordinator_prompt(
                            swarm_id=sid,
                            message=str(body.get("text") or ""),
                            channel=str(body.get("channel") or "main"),
                            mode=eff_mode,
                            model=eff_model,
                            thinking_level=eff_think,
                            account_id=str(body.get("account_id") or ""),
                            max_steps=eff_steps,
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

            if path.startswith("/api/swarms/") and path.endswith("/workspace"):
                sid = urllib.parse.unquote(path[len("/api/swarms/") : -len("/workspace")])
                try:
                    body = self._read_json_body()
                    ws = str(body.get("workspace_dir") or "").strip()
                    res = swarm_board.set_swarm_workspace(sid, ws, root=effective_root)
                    self._send_json(HTTPStatus.OK, res)
                except (ValueError, FileNotFoundError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path == "/api/omni/plugins/sync":
                ok, code, data = _omni_admin_request("POST", "/api/plugins/sync", {}, timeout=12)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data)
                return

            if path.startswith("/api/omni/plugins/") and (path.endswith("/enable") or path.endswith("/disable")):
                is_en = path.endswith("/enable")
                suffix = "/enable" if is_en else "/disable"
                pid = urllib.parse.unquote(path[len("/api/omni/plugins/") : -len(suffix)])
                ok, code, data = _omni_admin_request(
                    "POST",
                    f"/api/plugins/{urllib.parse.quote(pid, safe='')}{suffix}",
                    {},
                    timeout=8,
                )
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data)
                return

            if path == "/api/omni/skills/sync":
                ok, code, data = _omni_admin_request("POST", "/api/skills/sync", {}, timeout=12)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data)
                return

            if path.startswith("/api/omni/jobs/") and path.endswith("/stop"):
                jid = urllib.parse.unquote(path[len("/api/omni/jobs/") : -len("/stop")])
                ok, code, data = _omni_admin_request("POST", f"/api/jobs/{urllib.parse.quote(jid, safe='')}/stop", {}, timeout=6)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data)
                return

            if path.startswith("/api/omni/undo/") and path.endswith("/restore"):
                uid = urllib.parse.unquote(path[len("/api/omni/undo/") : -len("/restore")])
                ok, code, data = _omni_admin_request("POST", f"/api/undo/{urllib.parse.quote(uid, safe='')}", {}, timeout=8)
                self._send_json(HTTPStatus.OK if ok else (code or HTTPStatus.BAD_GATEWAY), data)
                return

            if path == "/api/workspace/browse":
                try:
                    import subprocess as _sp

                    py_code = (
                        "import tkinter as tk; from tkinter import filedialog; "
                        "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True); "
                        "p = filedialog.askdirectory(title='Pilih Folder Workspace Proyek'); "
                        "r.destroy(); print(p or '')"
                    )
                    proc = _sp.run(
                        [sys.executable, "-c", py_code],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=120,
                        creationflags=0x08000000 if os.name == "nt" else 0,
                    )
                    chosen = (proc.stdout or "").strip()
                    self._send_json(HTTPStatus.OK, {"ok": True, "canceled": not bool(chosen), "path": chosen})
                except Exception as exc:
                    self._send_json(HTTPStatus.OK, {"ok": False, "canceled": True, "path": "", "error": str(exc)})
                return

            if path == "/api/workspace/git-revert":
                try:
                    body = self._read_json_body()
                    sid = str(body.get("swarm_id") or "").strip()
                    rel = str(body.get("path") or "").strip()
                    ws = swarm_harness_api.resolve_workspace_dir(sid, root=effective_root)
                    if not ws:
                        self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Workspace belum diatur"})
                        return
                    self._send_json(HTTPStatus.OK, swarm_harness_api.git_revert_file(ws, rel))
                except PermissionError as exc:
                    self._send_json(HTTPStatus.FORBIDDEN, {"ok": False, "error": str(exc)})
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path == "/api/terminal/run":
                try:
                    body = self._read_json_body()
                    sid = str(body.get("swarm_id") or "").strip()
                    cmd = str(body.get("command") or "").strip()
                    ws = swarm_harness_api.resolve_workspace_dir(sid, root=effective_root) or Path.home()
                    session = _TERMINAL_MGR.run_command(sid, ws, cmd)
                    self._send_json(HTTPStatus.OK, {"ok": True, "session": session})
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path.startswith("/api/terminal/") and path.endswith("/kill"):
                tid = urllib.parse.unquote(path[len("/api/terminal/") : -len("/kill")])
                self._send_json(HTTPStatus.OK, _TERMINAL_MGR.kill_session(tid))
                return

            if path == "/api/automations":
                try:
                    body = self._read_json_body()
                    item = swarm_harness_api.create_automation(
                        name=str(body.get("name") or ""),
                        swarm_id=str(body.get("swarm_id") or ""),
                        prompt=str(body.get("prompt") or ""),
                        interval_minutes=int(body.get("interval_minutes") or 60),
                        root=effective_root,
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "automation": item})
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
                return

            if path.startswith("/api/automations/") and path.endswith("/toggle"):
                aid = urllib.parse.unquote(path[len("/api/automations/") : -len("/toggle")])
                found = swarm_harness_api.toggle_automation(aid, root=effective_root)
                self._send_json(HTTPStatus.OK if found else HTTPStatus.NOT_FOUND, {"ok": bool(found), "automation": found})
                return

            if path.startswith("/api/automations/") and path.endswith("/delete"):
                aid = urllib.parse.unquote(path[len("/api/automations/") : -len("/delete")])
                ok = swarm_harness_api.delete_automation(aid, root=effective_root)
                self._send_json(HTTPStatus.OK if ok else HTTPStatus.NOT_FOUND, {"ok": ok})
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
