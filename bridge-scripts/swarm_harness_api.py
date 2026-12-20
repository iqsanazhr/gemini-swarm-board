#!/usr/bin/env python3
"""Agentic Harness backend helpers for Gemini Swarm Board (AGY Edition).

Provides:
- Scoped workspace file explorer & file reader with strict path-traversal guard
- Git Code Review (status, numstat, unified diff, single-file revert)
- Interactive background Terminal runner (PowerShell, CREATE_NO_WINDOW, ring buffer)
- Local Automations store (interval prompt triggers per room)
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
import time
import uuid
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import swarm_board

SKIP_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        "target",
        "__pycache__",
        ".venv",
        "venv",
        "dist",
        "build",
        ".next",
        ".nuxt",
        ".cache",
    }
)
MAX_FILE_BYTES = 512 * 1024  # 512 KB
MAX_TERMINAL_LINES = 600
MAX_TERMINAL_SESSIONS = 24
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def resolve_workspace_dir(swarm_id: str, root: Path | None = None) -> Path | None:
    """Return resolved workspace Path for a swarm, or None if not configured."""
    if not swarm_id:
        return None
    try:
        st = swarm_board.get_status(swarm_id, root=root)
        raw = str((st.get("swarm") or {}).get("workspace_dir") or "").strip()
        if not raw:
            return None
        p = Path(raw).expanduser().resolve()
        return p if p.is_dir() else None
    except Exception:
        return None


def safe_workspace_path(workspace: Path, rel_path: str) -> Path:
    """Resolve `rel_path` strictly inside `workspace` or raise PermissionError."""
    base = workspace.resolve()
    clean = (rel_path or "").replace("\\", "/").lstrip("/")
    if not clean or clean == ".":
        return base
    candidate = (base / clean).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise PermissionError("Path berada di luar workspace yang diizinkan") from exc
    return candidate


def list_workspace_tree(
    workspace: Path,
    sub_path: str = "",
    max_entries: int = 300,
) -> dict[str, Any]:
    target = safe_workspace_path(workspace, sub_path)
    if not target.is_dir():
        raise FileNotFoundError("Direktori tidak ditemukan")
    entries: list[dict[str, Any]] = []
    try:
        children = sorted(
            target.iterdir(),
            key=lambda p: (not p.is_dir(), p.name.lower()),
        )
    except OSError as exc:
        raise RuntimeError(str(exc)) from exc

    for item in children:
        if item.name in SKIP_DIRS:
            continue
        try:
            is_dir = item.is_dir()
            st = item.stat()
            rel = str(item.relative_to(workspace.resolve())).replace("\\", "/")
            entries.append(
                {
                    "name": item.name,
                    "path": rel,
                    "is_dir": is_dir,
                    "size": 0 if is_dir else st.st_size,
                    "mtime": int(st.st_mtime),
                }
            )
        except OSError:
            continue
        if len(entries) >= max_entries:
            break

    rel_cur = str(target.relative_to(workspace.resolve())).replace("\\", "/")
    return {
        "ok": True,
        "workspace": str(workspace.resolve()),
        "sub_path": "" if rel_cur == "." else rel_cur,
        "entries": entries,
    }


def read_workspace_file(workspace: Path, rel_path: str) -> dict[str, Any]:
    target = safe_workspace_path(workspace, rel_path)
    if not target.is_file():
        raise FileNotFoundError("File tidak ditemukan")
    size = target.stat().st_size
    truncated = size > MAX_FILE_BYTES
    with target.open("rb") as f:
        raw = f.read(MAX_FILE_BYTES)
    # Detect binary
    if b"\x00" in raw[:4096]:
        return {
            "ok": True,
            "path": str(target.relative_to(workspace.resolve())).replace("\\", "/"),
            "size": size,
            "binary": True,
            "truncated": truncated,
            "content": "",
        }
    return {
        "ok": True,
        "path": str(target.relative_to(workspace.resolve())).replace("\\", "/"),
        "size": size,
        "binary": False,
        "truncated": truncated,
        "content": raw.decode("utf-8", errors="replace"),
    }


def _run_git(workspace: Path, args: list[str], timeout: int = 12) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(workspace),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return 127, "", "git tidak ditemukan di PATH"
    except subprocess.TimeoutExpired:
        return 124, "", "git timeout"
    except Exception as exc:
        return 1, "", str(exc)


def git_status(workspace: Path) -> dict[str, Any]:
    rc_top, out_top, err_top = _run_git(workspace, ["rev-parse", "--abbrev-ref", "HEAD"])
    if rc_top != 0:
        return {
            "ok": True,
            "is_git": False,
            "workspace": str(workspace),
            "branch": "",
            "files": [],
            "note": err_top.strip() or "Folder ini bukan repositori Git",
        }
    branch = out_top.strip()
    rc_st, out_st, _ = _run_git(workspace, ["status", "--porcelain=v1", "-uall"])
    _, out_num, _ = _run_git(workspace, ["diff", "--numstat"])
    _, out_num_cached, _ = _run_git(workspace, ["diff", "--cached", "--numstat"])

    stats: dict[str, tuple[int, int]] = {}
    for blob in (out_num, out_num_cached):
        for line in blob.splitlines():
            parts = line.split("\t")
            if len(parts) >= 3:
                try:
                    ins = int(parts[0]) if parts[0].isdigit() else 0
                    dels = int(parts[1]) if parts[1].isdigit() else 0
                except ValueError:
                    ins, dels = 0, 0
                fp = parts[2].replace("\\", "/")
                prev_i, prev_d = stats.get(fp, (0, 0))
                stats[fp] = (prev_i + ins, prev_d + dels)

    files: list[dict[str, Any]] = []
    if rc_st == 0:
        for line in out_st.splitlines():
            if len(line) < 4:
                continue
            xy = line[:2]
            fp = line[3:].strip().strip('"').replace("\\", "/")
            if " -> " in fp:
                fp = fp.split(" -> ", 1)[1].strip('"')
            ins, dels = stats.get(fp, (0, 0))
            code = xy.strip() or "M"
            files.append(
                {
                    "path": fp,
                    "status": code,
                    "added": ins,
                    "deleted": dels,
                }
            )
    return {
        "ok": True,
        "is_git": True,
        "workspace": str(workspace),
        "branch": branch,
        "files": files,
    }


def git_diff(workspace: Path, rel_path: str = "") -> dict[str, Any]:
    if rel_path:
        target = safe_workspace_path(workspace, rel_path)
        clean_rel = str(target.relative_to(workspace.resolve())).replace("\\", "/")
        rc, out, err = _run_git(workspace, ["diff", "HEAD", "--", clean_rel])
        if rc == 0 and not out.strip() and target.is_file():
            # Untracked new file preview as pseudo-diff
            info = read_workspace_file(workspace, clean_rel)
            if not info.get("binary"):
                lines = [f"+++ b/{clean_rel}"] + [
                    "+" + ln for ln in info["content"].splitlines()[:400]
                ]
                out = "\n".join(lines)
    else:
        rc, out, err = _run_git(workspace, ["diff", "HEAD"])
        clean_rel = ""
    if rc != 0 and not out:
        return {"ok": False, "path": clean_rel, "diff": "", "error": err.strip() or "git diff gagal"}
    if len(out) > MAX_FILE_BYTES:
        out = out[:MAX_FILE_BYTES] + "\n... [diff dipotong pada 512 KB]"
    return {"ok": True, "path": clean_rel, "diff": out}


def git_revert_file(workspace: Path, rel_path: str) -> dict[str, Any]:
    if not rel_path or not rel_path.strip():
        raise ValueError("path wajib diisi")
    target = safe_workspace_path(workspace, rel_path)
    clean_rel = str(target.relative_to(workspace.resolve())).replace("\\", "/")
    rc, _, err = _run_git(workspace, ["checkout", "HEAD", "--", clean_rel])
    if rc != 0:
        return {"ok": False, "path": clean_rel, "error": err.strip() or "Gagal revert file"}
    return {"ok": True, "path": clean_rel}


class TerminalManager:
    """In-memory local command runner for the Right Workbench Terminal tab."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._sessions: dict[str, dict[str, Any]] = {}
        self._procs: dict[str, subprocess.Popen[str]] = {}
        self._order: deque[str] = deque()

    def run_command(self, swarm_id: str, cwd: Path, command: str) -> dict[str, Any]:
        cmd = (command or "").strip()
        if not cmd:
            raise ValueError("command wajib diisi")
        sid = f"term-{uuid.uuid4().hex[:8]}"
        now = _now_iso()
        entry: dict[str, Any] = {
            "id": sid,
            "swarm_id": swarm_id,
            "cwd": str(cwd),
            "command": cmd,
            "status": "running",
            "exit_code": None,
            "started_at": now,
            "ended_at": None,
            "lines": deque(maxlen=MAX_TERMINAL_LINES),
        }
        with self._lock:
            self._sessions[sid] = entry
            self._order.appendleft(sid)
            while len(self._order) > MAX_TERMINAL_SESSIONS:
                old_id = self._order.pop()
                if old_id not in self._procs:
                    self._sessions.pop(old_id, None)

        shell_cmd = (
            ["powershell", "-NoProfile", "-Command", cmd]
            if os.name == "nt"
            else ["/bin/sh", "-c", cmd]
        )
        proc = subprocess.Popen(
            shell_cmd,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=CREATE_NO_WINDOW,
        )
        with self._lock:
            self._procs[sid] = proc

        def _reader() -> None:
            try:
                assert proc.stdout is not None
                for raw in proc.stdout:
                    with self._lock:
                        entry["lines"].append(raw.rstrip("\r\n"))
            except Exception as exc:
                with self._lock:
                    entry["lines"].append(f"[reader error] {exc}")
            finally:
                rc = proc.wait()
                with self._lock:
                    entry["exit_code"] = rc
                    if entry["status"] == "running":
                        entry["status"] = "done" if rc == 0 else "failed"
                    entry["ended_at"] = _now_iso()
                    self._procs.pop(sid, None)

        t = threading.Thread(target=_reader, daemon=True, name=f"swarm-{sid}")
        t.start()
        return self._serialize(entry)

    def _serialize(self, entry: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": entry["id"],
            "swarm_id": entry["swarm_id"],
            "cwd": entry["cwd"],
            "command": entry["command"],
            "status": entry["status"],
            "exit_code": entry["exit_code"],
            "started_at": entry["started_at"],
            "ended_at": entry["ended_at"],
            "output": "\n".join(entry["lines"]),
        }

    def list_sessions(self, swarm_id: str = "") -> list[dict[str, Any]]:
        with self._lock:
            out: list[dict[str, Any]] = []
            for sid in list(self._order):
                e = self._sessions.get(sid)
                if not e:
                    continue
                if swarm_id and e["swarm_id"] != swarm_id:
                    continue
                out.append(self._serialize(e))
            return out

    def kill_session(self, session_id: str) -> dict[str, Any]:
        with self._lock:
            proc = self._procs.get(session_id)
            entry = self._sessions.get(session_id)
        if not entry:
            return {"ok": False, "error": "Session tidak ditemukan"}
        if proc:
            try:
                proc.terminate()
            except Exception:
                pass
            with self._lock:
                entry["status"] = "killed"
                entry["ended_at"] = _now_iso()
        return {"ok": True, "id": session_id, "status": entry["status"]}


# ==================== LOCAL AUTOMATIONS STORE ====================
_AUTO_LOCK = threading.Lock()


def _automations_path(root: Path | None = None) -> Path:
    base = root or swarm_board.SWARM_ROOT
    return base / "_automations.json"


def list_automations(root: Path | None = None) -> list[dict[str, Any]]:
    p = _automations_path(root)
    with _AUTO_LOCK:
        if not p.is_file():
            return []
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []


def _save_automations(items: list[dict[str, Any]], root: Path | None = None) -> None:
    p = _automations_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def create_automation(
    name: str,
    swarm_id: str,
    prompt: str,
    interval_minutes: int = 60,
    root: Path | None = None,
) -> dict[str, Any]:
    nm = (name or "").strip() or "Scheduled Task"
    pr = (prompt or "").strip()
    if not pr:
        raise ValueError("prompt wajib diisi")
    iv = max(1, min(int(interval_minutes or 60), 10080))
    item = {
        "id": f"auto-{uuid.uuid4().hex[:8]}",
        "name": nm,
        "swarm_id": swarm_id.strip(),
        "prompt": pr,
        "interval_minutes": iv,
        "enabled": True,
        "created_at": _now_iso(),
        "last_run_at": None,
        "last_run_epoch": 0,
    }
    with _AUTO_LOCK:
        items = list_automations(root) if False else []
        p = _automations_path(root)
        if p.is_file():
            try:
                loaded = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(loaded, list):
                    items = loaded
            except Exception:
                items = []
        items.insert(0, item)
        _save_automations(items, root)
    return item


def toggle_automation(auto_id: str, enabled: bool | None = None, root: Path | None = None) -> dict[str, Any] | None:
    with _AUTO_LOCK:
        p = _automations_path(root)
        items = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else []
        found = None
        for it in items:
            if it.get("id") == auto_id:
                it["enabled"] = (not bool(it.get("enabled"))) if enabled is None else bool(enabled)
                found = it
                break
        if found is not None:
            _save_automations(items, root)
        return found


def delete_automation(auto_id: str, root: Path | None = None) -> bool:
    with _AUTO_LOCK:
        p = _automations_path(root)
        if not p.is_file():
            return False
        items = json.loads(p.read_text(encoding="utf-8"))
        new_items = [it for it in items if it.get("id") != auto_id]
        if len(new_items) == len(items):
            return False
        _save_automations(new_items, root)
        return True
