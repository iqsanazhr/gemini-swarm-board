#!/usr/bin/env python3
"""Shared local message board & coordinator engine for Gemini Desktop /swarm.

Stores state in ~/.gemini/antigravity/scratch/swarms/<swarm_id>/:
  - swarm.json     : metadata
  - members.json   : member registry & status
  - board.jsonl    : append-only message board (#seq, @mentions)
  - locks.json     : advisory file locks to avoid concurrent edits
  - .lock          : exclusive OS lock file (msvcrt on Windows, fcntl on POSIX)
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

SWARM_ROOT = Path.home() / ".gemini" / "antigravity" / "scratch" / "swarms"
_MENTION_RE = re.compile(r"@([a-zA-Z0-9_-]+)")
_VALID_ID_RE = re.compile(r"^[a-zA-Z0-9_-]+$")
_VALID_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,31}$")

_HARNESS_ROOT = (
    Path.home()
    / ".gemini"
    / "antigravity"
    / "scratch"
    / "gemini-desktop-swarm"
    / "agent-harness"
)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _validate_swarm_id(swarm_id: str) -> str:
    sid = (swarm_id or "").strip()
    if not sid or not _VALID_ID_RE.match(sid):
        raise ValueError(f"Invalid swarm_id: '{swarm_id}'")
    return sid


def _validate_member_name(name: str) -> str:
    nm = (name or "").strip().lower()
    if not nm or not _VALID_NAME_RE.match(nm):
        raise ValueError(
            f"Invalid member name '{name}'. Use 1-32 chars of letters, digits, '-' or '_'."
        )
    return nm


def _norm_path(path: str) -> str:
    return os.path.normcase(os.path.abspath(os.path.expanduser(path)))


def get_swarm_dir(swarm_id: str, root: Path | None = None) -> Path:
    base = root or SWARM_ROOT
    return base / _validate_swarm_id(swarm_id)


@contextlib.contextmanager
def _swarm_lock(swarm_dir: Path, timeout: float = 10.0) -> Iterator[None]:
    """Cross-platform exclusive file lock (msvcrt on Windows, fcntl on POSIX)."""
    swarm_dir.mkdir(parents=True, exist_ok=True)
    lock_file = swarm_dir / ".lock"
    f = open(lock_file, "a+b")
    acquired = False
    deadline = time.monotonic() + timeout
    try:
        while True:
            try:
                if os.name == "nt":
                    import msvcrt

                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
                break
            except (OSError, BlockingIOError):
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out acquiring lock for {swarm_dir.name}")
                time.sleep(0.02)
        yield
    finally:
        if acquired:
            try:
                if os.name == "nt":
                    import msvcrt

                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
        f.close()


def _atomic_write_json(path: Path, data: Any) -> None:
    """Write JSON atomically using temp file + os.replace (caller holds lock)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_f:
            json.dump(data, tmp_f, indent=2, ensure_ascii=False)
            tmp_f.flush()
            os.fsync(tmp_f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _read_board_unlocked(swarm_dir: Path, since: int = 0, channel: str | None = None) -> list[dict[str, Any]]:
    board_path = swarm_dir / "board.jsonl"
    if not board_path.exists():
        return []
    messages: list[dict[str, Any]] = []
    with board_path.open("r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if int(entry.get("seq", 0)) <= since:
                continue
            if channel and channel != "*" and entry.get("channel", "main") != channel:
                continue
            messages.append(entry)
    return messages


def extract_mentions(text: str) -> list[str]:
    seen: list[str] = []
    for m in _MENTION_RE.finditer(text or ""):
        token = m.group(1).lower()
        if token not in seen:
            seen.append(token)
    return seen


def _maybe_notify(title: str, message: str) -> dict[str, Any]:
    try:
        gd = _import_gemini_desktop()
        return gd.notify(title, message)
    except Exception as exc:
        return {"ok": False, "detail": str(exc)}


def _import_gemini_desktop() -> Any:
    try:
        from cli_anything.gemini_desktop.core import desktop as gd

        return gd
    except ImportError:
        if _HARNESS_ROOT.is_dir() and str(_HARNESS_ROOT) not in sys.path:
            sys.path.insert(0, str(_HARNESS_ROOT))
        from cli_anything.gemini_desktop.core import desktop as gd

        return gd


def create_swarm(
    title: str,
    coordinator: str = "coordinator",
    root: Path | None = None,
    workspace_dir: str = "",
) -> dict[str, Any]:
    coord = _validate_member_name(coordinator)
    slug = re.sub(r"[^a-z0-9]+", "-", (title or "swarm").lower()).strip("-")[:20] or "swarm"
    swarm_id = f"{slug}-{uuid.uuid4().hex[:6]}"
    sdir = get_swarm_dir(swarm_id, root=root)
    ws_clean = ""
    if workspace_dir and workspace_dir.strip():
        wp = Path(workspace_dir.strip()).expanduser().resolve()
        if wp.is_dir():
            ws_clean = str(wp)

    with _swarm_lock(sdir):
        now = _now_iso()
        meta = {
            "swarm_id": swarm_id,
            "title": title.strip() or swarm_id,
            "coordinator": coord,
            "created_at": now,
            "state": "active",
            "workspace_dir": ws_clean,
        }
        members = {
            coord: {
                "name": coord,
                "role": "coordinator",
                "chat_title": "",
                "status": "waiting",
                "last_seen_seq": 0,
                "updated_at": now,
            }
        }
        _atomic_write_json(sdir / "swarm.json", meta)
        _atomic_write_json(sdir / "members.json", members)
        _atomic_write_json(sdir / "locks.json", {})
        (sdir / "board.jsonl").touch(exist_ok=True)

    return {"ok": True, **meta, "swarm_dir": str(sdir)}


def archive_swarm(
    swarm_id: str, archived: bool = True, root: Path | None = None
) -> dict[str, Any]:
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    with _swarm_lock(sdir):
        meta = _read_json(sdir / "swarm.json", {})
        meta["state"] = "archived" if archived else "active"
        meta["updated_at"] = _now_iso()
        _atomic_write_json(sdir / "swarm.json", meta)
    return {"ok": True, "swarm_id": swarm_id, "state": meta["state"]}


def delete_swarm(swarm_id: str, root: Path | None = None) -> dict[str, Any]:
    import shutil

    sdir = get_swarm_dir(swarm_id, root=root)
    if not sdir.exists():
        return {"ok": True, "deleted": False, "reason": "not_found", "swarm_id": swarm_id}
    shutil.rmtree(sdir)
    return {"ok": True, "deleted": True, "swarm_id": swarm_id}


def create_worker_worktree(
    repo_path: str, swarm_id: str, name: str, root: Path | None = None
) -> dict[str, Any]:
    """Create an isolated git worktree under swarms/<id>/worktrees/<name>."""
    import subprocess

    repo = Path(repo_path).expanduser().resolve()
    if not repo.is_dir():
        raise FileNotFoundError(f"Repo path not found: {repo}")
    top = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if top.returncode != 0:
        raise RuntimeError(f"Not a git repository: {repo}")
    git_root = Path(top.stdout.strip())
    sdir = get_swarm_dir(swarm_id, root=root)
    wt_dir = sdir / "worktrees" / _validate_member_name(name)
    wt_dir.parent.mkdir(parents=True, exist_ok=True)
    branch = f"swarm/{_validate_swarm_id(swarm_id)}/{_validate_member_name(name)}"

    if wt_dir.exists():
        return {"ok": True, "worktree": str(wt_dir), "branch": branch, "reused": True}

    proc = subprocess.run(
        ["git", "-C", str(git_root), "worktree", "add", "-b", branch, str(wt_dir)],
        capture_output=True,
        text=True,
        timeout=20,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git worktree add failed: {(proc.stderr or proc.stdout).strip()}")
    return {"ok": True, "worktree": str(wt_dir), "branch": branch, "reused": False}


def pin_swarm(
    swarm_id: str,
    pinned: bool = True,
    root: Path | None = None,
) -> dict[str, Any]:
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    with _swarm_lock(sdir):
        meta = _read_json(sdir / "swarm.json", {})
        meta["pinned"] = bool(pinned)
        meta["updated_at"] = _now_iso()
        _atomic_write_json(sdir / "swarm.json", meta)
    return {"ok": True, "swarm_id": swarm_id, "pinned": bool(pinned)}


def set_swarm_workspace(
    swarm_id: str,
    workspace_dir: str,
    root: Path | None = None,
) -> dict[str, Any]:
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    ws_clean = ""
    if workspace_dir and workspace_dir.strip():
        wp = Path(workspace_dir.strip()).expanduser().resolve()
        if not wp.is_dir():
            raise ValueError(f"Workspace folder tidak ditemukan: '{workspace_dir}'")
        ws_clean = str(wp)
    with _swarm_lock(sdir):
        meta = _read_json(sdir / "swarm.json", {})
        meta["workspace_dir"] = ws_clean
        meta["updated_at"] = _now_iso()
        _atomic_write_json(sdir / "swarm.json", meta)
    return {"ok": True, "swarm_id": swarm_id, "workspace_dir": ws_clean}


def list_swarms(root: Path | None = None) -> dict[str, Any]:
    base = root or SWARM_ROOT
    if not base.exists():
        return {"ok": True, "swarms": []}
    items: list[dict[str, Any]] = []
    for d in sorted(base.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not d.is_dir():
            continue
        meta = _read_json(d / "swarm.json", None)
        if not meta:
            continue
        msgs = _read_board_unlocked(d, since=0, channel="*")
        members = _read_json(d / "members.json", {})
        has_running = any(
            str(m.get("status", "")).lower() in ("working", "running", "active")
            for m in members.values()
            if isinstance(m, dict)
        )
        last_activity = (
            msgs[-1].get("ts")
            if msgs and msgs[-1].get("ts")
            else meta.get("updated_at") or meta.get("created_at") or ""
        )
        items.append(
            {
                **meta,
                "pinned": bool(meta.get("pinned", False)),
                "workspace_dir": meta.get("workspace_dir", ""),
                "member_count": len(members),
                "message_count": len(msgs),
                "last_seq": msgs[-1]["seq"] if msgs else 0,
                "has_running_worker": has_running,
                "last_activity_at": last_activity,
            }
        )
    return {"ok": True, "swarms": items}


def join_swarm(
    swarm_id: str,
    name: str,
    role: str = "worker",
    chat_title: str = "",
    root: Path | None = None,
) -> dict[str, Any]:
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")

    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        now = _now_iso()
        existing = members.get(nm, {})
        members[nm] = {
            "name": nm,
            "role": role or existing.get("role", "worker"),
            "chat_title": chat_title or existing.get("chat_title", ""),
            "status": "working",
            "last_seen_seq": int(existing.get("last_seen_seq", 0)),
            "updated_at": now,
        }
        _atomic_write_json(sdir / "members.json", members)
        return {"ok": True, "swarm_id": swarm_id, "member": members[nm]}


_STATUS_TAG_RE = re.compile(r"^(?:@[a-zA-Z0-9_-]+\s+)*\[(done|blocker)\](?=\s|$|[:.,!])", re.IGNORECASE)


def _detect_status_tag(text: str) -> str | None:
    """Detect [done] or [blocker] only when used as a leading status tag (after @mentions)."""
    m = _STATUS_TAG_RE.match((text or "").strip())
    return m.group(1).lower() if m else None


def post_message(
    swarm_id: str,
    sender: str,
    text: str,
    channel: str = "main",
    notify: bool = False,
    root: Path | None = None,
) -> dict[str, Any]:
    snd = _validate_member_name(sender)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    msg_text = (text or "").strip()
    if not msg_text:
        raise ValueError("Message text must not be empty")

    mentions = extract_mentions(msg_text)
    status_tag = _detect_status_tag(msg_text)
    is_done = status_tag == "done"
    is_blocker = status_tag == "blocker"

    with _swarm_lock(sdir):
        existing = _read_board_unlocked(sdir, since=0, channel="*")
        next_seq = (int(existing[-1]["seq"]) + 1) if existing else 1
        entry = {
            "seq": next_seq,
            "ts": _now_iso(),
            "sender": snd,
            "channel": channel or "main",
            "mentions": mentions,
            "text": msg_text,
        }
        with (sdir / "board.jsonl").open("a", encoding="utf-8") as bf:
            bf.write(json.dumps(entry, ensure_ascii=False) + "\n")
            bf.flush()

        members = _read_json(sdir / "members.json", {})
        member = members.get(snd, {"name": snd, "role": "worker", "chat_title": ""})
        member["last_seen_seq"] = next_seq
        member["updated_at"] = entry["ts"]
        if is_done:
            member["status"] = "done"
            tasks = member.get("tasks")
            if isinstance(tasks, list) and tasks:
                for t in tasks:
                    if t.get("status") in ("pending", "in_progress"):
                        t["status"] = "done"
                done_cnt = sum(1 for t in tasks if t.get("status") in ("done", "skipped"))
                member["progress"] = {"done": done_cnt, "total": len(tasks)}
            member["current_task"] = "Selesai"
        elif is_blocker:
            member["status"] = "blocked"
            clean_blocker = re.sub(r"^(?:@[a-zA-Z0-9_-]+\s+)*\[blocker\]\s*", "", msg_text, flags=re.IGNORECASE)
            member["current_task"] = (clean_blocker or msg_text)[:90]
        else:
            member["status"] = "working"
        members[snd] = member
        _atomic_write_json(sdir / "members.json", members)

    toast_result = None
    if notify or is_done or is_blocker:
        tag = "[DONE]" if is_done else ("[BLOCKER]" if is_blocker else "UPDATE")
        toast_result = _maybe_notify(f"Swarm {swarm_id} {tag}", f"{snd}: {msg_text[:160]}")

    result: dict[str, Any] = {"ok": True, "swarm_id": swarm_id, "entry": entry}
    if toast_result is not None:
        result["toast"] = toast_result
    return result


def read_board(
    swarm_id: str,
    since: int = 0,
    channel: str = "main",
    root: Path | None = None,
) -> dict[str, Any]:
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    with _swarm_lock(sdir):
        msgs = _read_board_unlocked(sdir, since=since, channel=channel)
        all_msgs = _read_board_unlocked(sdir, since=0, channel="*")
        last_seq = int(all_msgs[-1]["seq"]) if all_msgs else 0
    return {
        "ok": True,
        "swarm_id": swarm_id,
        "channel": channel,
        "since": since,
        "last_seq": last_seq,
        "count": len(msgs),
        "messages": msgs,
    }


def wait_for_messages(
    swarm_id: str,
    name: str,
    since: int = 0,
    timeout_sec: int = 25,
    mentions_only: bool = True,
    channel: str = "main",
    root: Path | None = None,
) -> dict[str, Any]:
    """Short long-polling (capped at 25s for safe Gemini/ngrok HTTP timeouts)."""
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")

    capped_timeout = max(0, min(int(timeout_sec), 25))
    deadline = time.monotonic() + capped_timeout

    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        if nm in members and members[nm].get("status") not in ("done", "blocked"):
            members[nm]["status"] = "waiting"
            members[nm]["updated_at"] = _now_iso()
            _atomic_write_json(sdir / "members.json", members)

    while True:
        with _swarm_lock(sdir):
            msgs = _read_board_unlocked(sdir, since=since, channel=channel)
            if mentions_only:
                matched = [
                    m
                    for m in msgs
                    if m.get("sender") != nm
                    and (nm in m.get("mentions", []) or "all" in m.get("mentions", []))
                ]
            else:
                matched = [m for m in msgs if m.get("sender") != nm]
            all_msgs = _read_board_unlocked(sdir, since=0, channel="*")
            last_seq = int(all_msgs[-1]["seq"]) if all_msgs else 0

        if matched:
            with _swarm_lock(sdir):
                members = _read_json(sdir / "members.json", {})
                if nm in members:
                    members[nm]["status"] = "working"
                    members[nm]["last_seen_seq"] = max(
                        int(members[nm].get("last_seen_seq", 0)),
                        int(matched[-1]["seq"]),
                    )
                    members[nm]["updated_at"] = _now_iso()
                    _atomic_write_json(sdir / "members.json", members)
            return {
                "ok": True,
                "swarm_id": swarm_id,
                "name": nm,
                "timed_out": False,
                "last_seq": last_seq,
                "messages": matched,
            }

        if time.monotonic() >= deadline:
            return {
                "ok": True,
                "swarm_id": swarm_id,
                "name": nm,
                "timed_out": True,
                "last_seq": last_seq,
                "messages": [],
                "status": get_status(swarm_id, root=root).get("members", {}),
            }
        time.sleep(0.4)


def get_status(swarm_id: str, root: Path | None = None) -> dict[str, Any]:
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    with _swarm_lock(sdir):
        meta = _read_json(sdir / "swarm.json", {})
        members = _read_json(sdir / "members.json", {})
        locks = _read_json(sdir / "locks.json", {})
        all_msgs = _read_board_unlocked(sdir, since=0, channel="*")
        last_seq = int(all_msgs[-1]["seq"]) if all_msgs else 0
    return {
        "ok": True,
        "swarm": meta,
        "last_seq": last_seq,
        "message_count": len(all_msgs),
        "members": members,
        "locks": locks,
    }


def acquire_lock(
    swarm_id: str,
    name: str,
    path: str,
    note: str = "",
    root: Path | None = None,
) -> dict[str, Any]:
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    key = _norm_path(path)
    with _swarm_lock(sdir):
        locks = _read_json(sdir / "locks.json", {})
        existing = locks.get(key)
        if existing and existing.get("owner") != nm:
            return {
                "ok": False,
                "conflict": True,
                "path": path,
                "held_by": existing.get("owner"),
                "locked_at": existing.get("locked_at"),
                "note": existing.get("note", ""),
            }
        locks[key] = {
            "owner": nm,
            "path": path,
            "locked_at": _now_iso(),
            "note": note,
        }
        _atomic_write_json(sdir / "locks.json", locks)
        # Auto-sync worker active task indicator from file lock
        members = _read_json(sdir / "members.json", {})
        if nm in members:
            fname = Path(path).name or path
            members[nm]["current_task"] = f"Mengedit {fname}"
            if members[nm].get("status") in ("waiting", "pending_manual_spawn"):
                members[nm]["status"] = "working"
            members[nm]["updated_at"] = _now_iso()
            _atomic_write_json(sdir / "members.json", members)
    return {"ok": True, "locked": True, "owner": nm, "path": path}


def release_lock(
    swarm_id: str,
    name: str,
    path: str,
    force: bool = False,
    root: Path | None = None,
) -> dict[str, Any]:
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    key = _norm_path(path)
    with _swarm_lock(sdir):
        locks = _read_json(sdir / "locks.json", {})
        existing = locks.get(key)
        if not existing:
            return {"ok": True, "released": False, "reason": "not_locked", "path": path}
        if existing.get("owner") != nm and not force:
            return {
                "ok": False,
                "released": False,
                "held_by": existing.get("owner"),
                "path": path,
            }
        del locks[key]
        _atomic_write_json(sdir / "locks.json", locks)
        members = _read_json(sdir / "members.json", {})
        if nm in members:
            fname = Path(path).name or path
            if members[nm].get("current_task") == f"Mengedit {fname}":
                # Revert to first in_progress task if available
                in_prog = next(
                    (t.get("title") for t in members[nm].get("tasks", []) if t.get("status") == "in_progress"),
                    "",
                )
                members[nm]["current_task"] = in_prog
                members[nm]["updated_at"] = _now_iso()
                _atomic_write_json(sdir / "members.json", members)
    return {"ok": True, "released": True, "path": path}


_ALLOWED_TASK_STATUSES = frozenset({"pending", "in_progress", "done", "blocked", "skipped"})


def update_worker_tasks(
    swarm_id: str,
    name: str,
    tasks: list[Any] | None = None,
    current_task: str | None = None,
    root: Path | None = None,
) -> dict[str, Any]:
    """Set/update a worker's live task checklist, current_task, and progress counter."""
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")

    normalized: list[dict[str, str]] | None = None
    if tasks is not None:
        normalized = []
        for idx, item in enumerate(tasks, 1):
            if isinstance(item, str):
                title = item.strip()
                status = "pending"
                tid = f"t{idx}"
            elif isinstance(item, dict):
                title = str(item.get("title") or item.get("text") or "").strip()
                status = str(item.get("status") or "pending").strip().lower()
                tid = str(item.get("id") or f"t{idx}")
            else:
                continue
            if not title:
                continue
            if status not in _ALLOWED_TASK_STATUSES:
                status = "pending"
            normalized.append({"id": tid, "title": title[:120], "status": status})

    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        member = members.get(
            nm,
            {
                "name": nm,
                "role": "worker",
                "chat_title": "",
                "status": "working",
                "last_seen_seq": 0,
            },
        )
        if normalized is not None:
            member["tasks"] = normalized
            done_cnt = sum(1 for t in normalized if t["status"] in ("done", "skipped"))
            member["progress"] = {"done": done_cnt, "total": len(normalized)}
            if not current_task:
                active = next((t["title"] for t in normalized if t["status"] == "in_progress"), "")
                member["current_task"] = active
        if current_task is not None and current_task != "":
            member["current_task"] = current_task.strip()[:120]
        if member.get("status") == "waiting":
            member["status"] = "working"
        member["updated_at"] = _now_iso()
        members[nm] = member
        _atomic_write_json(sdir / "members.json", members)

    return {
        "ok": True,
        "swarm_id": swarm_id,
        "name": nm,
        "current_task": member.get("current_task", ""),
        "progress": member.get("progress", {"done": 0, "total": 0}),
        "tasks": member.get("tasks", []),
    }


def build_worker_brief(swarm_id: str, name: str, role: str, brief: str, brief_seq: int) -> str:
    return (
        f"[SWARM WORKER BRIEF]\n"
        f"swarm_id: {swarm_id}\n"
        f"name: {name}\n"
        f"role: {role}\n"
        f"brief_seq: #{brief_seq}\n\n"
        f"Tugas kamu:\n{brief.strip()}\n\n"
        f"Protokol wajib (gunakan MCP bridge-mcp-agy / agy-omni):\n"
        f"1. Panggil agy_swarm_join(swarm_id=\"{swarm_id}\", name=\"{name}\", role=\"{role}\").\n"
        f"2. Laporkan rencana langkah awal & update progres agar tampil live di Dashboard:\n"
        f"   agy_swarm_task(swarm_id=\"{swarm_id}\", name=\"{name}\", tasks_json='[{{\"title\":\"...\",\"status\":\"in_progress\"}}]')\n"
        f"3. Sebelum mengedit file apa pun, panggil agy_swarm_lock(swarm_id=\"{swarm_id}\", name=\"{name}\", path=\"...\"). Setelah selesai mengedit, panggil agy_swarm_unlock.\n"
        f"4. Rujuk pesan sebelumnya lewat nomor #seq (jangan copy-paste panjang).\n"
        f"5. Saat tugas selesai, lapor ke board dengan:\n"
        f"   agy_swarm_post(swarm_id=\"{swarm_id}\", sender=\"{name}\", text=\"@coordinator [done] <ringkasan hasil & bukti>\")\n"
        f"   Jika terblokir, awali dengan \"@coordinator [blocker] <alasan>\".\n"
    )


def detect_new_chat_title(
    before_titles: list[str], after_titles: list[str]
) -> str | None:
    """Return the topmost sidebar chat title present in after_titles but not before_titles."""
    before_set = {t.strip() for t in before_titles if (t or "").strip()}
    for title in after_titles:
        clean = (title or "").strip()
        if clean and clean not in before_set:
            return clean
    return None


def _safe_list_chat_titles(gd: Any, timeout: float = 4.0) -> list[str]:
    try:
        res = gd.list_chats(timeout=timeout)
        return [str(c.get("name") or "").strip() for c in res.get("chats", []) if c.get("name")]
    except Exception:
        return []


def update_member_chat_title(
    swarm_id: str,
    name: str,
    chat_title: str,
    root: Path | None = None,
) -> dict[str, Any]:
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        if nm not in members:
            raise LookupError(f"Member '{nm}' not found in swarm '{swarm_id}'")
        members[nm]["chat_title"] = chat_title.strip()
        members[nm]["updated_at"] = _now_iso()
        _atomic_write_json(sdir / "members.json", members)
        return {"ok": True, "swarm_id": swarm_id, "member": members[nm]}


def build_followup_prompt(swarm_id: str, name: str, message: str, seq: int) -> str:
    return (
        f"[SWARM FOLLOW-UP #{seq}]\n"
        f"swarm_id: {swarm_id}\n"
        f"name: {name}\n\n"
        f"Instruksi revisi dari Coordinator:\n{message.strip()}\n\n"
        f"Protokol:\n"
        f"1. Jika perlu edit file, wajib agy_swarm_lock dulu lalu agy_swarm_unlock setelah selesai.\n"
        f"2. Setelah selesai, lapor ke board:\n"
        f"   agy_swarm_post(swarm_id=\"{swarm_id}\", sender=\"{name}\", text=\"@coordinator [done] <ringkasan revisi & bukti> (Ref #{seq})\")\n"
        f"   Jika terblokir, awali dengan \"@coordinator [blocker] <alasan>\".\n"
    )


def _import_web2api_worker():
    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import web2api_worker

    return web2api_worker


def spawn_worker_chat(
    swarm_id: str,
    name: str,
    role: str,
    brief: str,
    mode: str = "task",
    workspace: str = "inherit",
    repo_path: str = "",
    model: str = "",
    account_id: str = "",
    max_steps: int = 12,
    dry_run: bool = False,
    capture_title_timeout: float = 18.0,
    root: Path | None = None,
) -> dict[str, Any]:
    """Post brief to board and spawn a worker via Web2API headless runner or Gemini Desktop UIA.

    Supported modes:
    - 'web2api'    : headless HTTP `/v1/chat/completions` + local tool-calling loop
    - 'omni_agent' : headless HTTP `/v1/agent/run` powered by gemini-omni daemon
    - 'task'/'chat': Gemini Desktop Windows UIA (legacy/hybrid fallback)

    If workspace == 'worktree' and repo_path is given, creates an isolated git worktree.
    """
    nm = _validate_member_name(name)
    norm_mode = (mode or "task").strip().lower()
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")

    wt_info: dict[str, Any] | None = None
    effective_brief = brief.strip()
    if (workspace or "inherit").strip().lower() == "worktree" and repo_path:
        wt_info = create_worker_worktree(repo_path, swarm_id, nm, root=root)
        effective_brief = (
            f"WORKSPACE ISOLATED (git worktree): {wt_info['worktree']}\n"
            f"Branch: {wt_info['branch']}\n"
            f"Wajib bekerja HANYA di dalam folder worktree tersebut.\n\n"
            f"{effective_brief}"
        )

    join_swarm(swarm_id, nm, role=role, root=root)
    posted = post_message(
        swarm_id,
        sender="coordinator",
        text=f"@{nm} ({role}) {effective_brief}",
        channel="main",
        notify=False,
        root=root,
    )
    brief_seq = posted["entry"]["seq"]
    prompt = build_worker_brief(swarm_id, nm, role, effective_brief, brief_seq)

    # Headless Web2API / omni_agent path (0 UI scan, 0 clipboard, true parallel)
    if norm_mode in ("web2api", "omni_agent"):
        ws_root = wt_info["worktree"] if wt_info else (repo_path or "")
        w2a_res: dict[str, Any]
        spawned_ok = False
        if not dry_run:
            # Responsible concurrency guard (configurable via gemini-desktop-swarm-settings.json)
            max_conc = 2
            try:
                cfg_path = Path.home() / ".gemini" / "antigravity" / "scratch" / "gemini-desktop-swarm-settings.json"
                if cfg_path.is_file():
                    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
                    max_conc = max(1, int(cfg.get("max_concurrent_workers", 2)))
            except Exception:
                max_conc = 2
            active_w2a = sum(
                1
                for mname, mdata in _read_json(sdir / "members.json", {}).items()
                if mname != nm
                and (mdata.get("engine") or mdata.get("mode")) in ("web2api", "omni_agent")
                and mdata.get("status") == "working"
                and mdata.get("worker_pid")
            )
            if active_w2a >= max_conc:
                return {
                    "ok": False,
                    "swarm_id": swarm_id,
                    "worker": nm,
                    "mode": norm_mode,
                    "error": f"Concurrency limit tercapai ({active_w2a}/{max_conc} worker Web2API aktif). Tunggu selesai atau naikkan max_concurrent_workers di Pengaturan.",
                    "rate_limited": True,
                }
        if dry_run:
            w2a_res = {
                "ok": True,
                "dry_run": True,
                "engine": norm_mode,
                "model": model or None,
                "workspace_root": ws_root or None,
            }
            spawned_ok = True
        else:
            try:
                w2a = _import_web2api_worker()
                w2a_res = w2a.spawn_background_worker(
                    swarm_id=swarm_id,
                    name=nm,
                    role=role,
                    prompt=effective_brief,
                    action="run",
                    engine=norm_mode,
                    model=model,
                    account_id=account_id,
                    workspace_root=ws_root,
                    max_steps=max_steps,
                    root=root,
                )
                spawned_ok = bool(w2a_res.get("ok"))
            except Exception as exc:
                w2a_res = {"ok": False, "error": str(exc)}
                spawned_ok = False

        with _swarm_lock(sdir):
            members = _read_json(sdir / "members.json", {})
            if nm in members:
                members[nm]["status"] = "working" if spawned_ok else "pending_manual_spawn"
                members[nm]["mode"] = norm_mode
                members[nm]["engine"] = norm_mode
                if model:
                    members[nm]["model"] = model
                if account_id:
                    members[nm]["account_id"] = account_id
                if w2a_res.get("pid"):
                    members[nm]["worker_pid"] = w2a_res["pid"]
                if w2a_res.get("log_file"):
                    members[nm]["log_file"] = w2a_res["log_file"]
                if wt_info:
                    members[nm]["worktree"] = wt_info["worktree"]
                    members[nm]["branch"] = wt_info["branch"]
                members[nm]["updated_at"] = _now_iso()
                _atomic_write_json(sdir / "members.json", members)

        return {
            "ok": True,
            "swarm_id": swarm_id,
            "worker": nm,
            "role": role,
            "mode": norm_mode,
            "engine": norm_mode,
            "model": model or None,
            "brief_seq": brief_seq,
            "chat_title": None,
            "worktree": wt_info["worktree"] if wt_info else None,
            "branch": wt_info["branch"] if wt_info else None,
            "spawned_headless": spawned_ok,
            "spawned_in_desktop": False,
            "worker_pid": w2a_res.get("pid"),
            "log_file": w2a_res.get("log_file"),
            "web2api_result": w2a_res,
            "worker_prompt": effective_brief if dry_run else None,
        }

    captured_title: str | None = None
    try:
        gd = _import_gemini_desktop()
        before_titles = _safe_list_chat_titles(gd, timeout=3.0) if not dry_run else []
        ui_res = gd.new_chat(prompt=prompt, mode="task", send=True, dry_run=dry_run)
        spawned_ok = bool(ui_res.get("ok"))

        if spawned_ok and not dry_run and capture_title_timeout > 0:
            deadline = time.monotonic() + capture_title_timeout
            while time.monotonic() <= deadline:
                time.sleep(1.5)
                after_titles = _safe_list_chat_titles(gd, timeout=3.0)
                found = detect_new_chat_title(before_titles, after_titles)
                if found:
                    captured_title = found
                    break
    except Exception as exc:
        ui_res = {"ok": False, "error": str(exc)}
        spawned_ok = False

    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        if nm in members:
            members[nm]["status"] = "waiting" if spawned_ok else "pending_manual_spawn"
            members[nm]["mode"] = norm_mode
            members[nm]["engine"] = "uia"
            if captured_title:
                members[nm]["chat_title"] = captured_title
            if wt_info:
                members[nm]["worktree"] = wt_info["worktree"]
                members[nm]["branch"] = wt_info["branch"]
            members[nm]["updated_at"] = _now_iso()
            _atomic_write_json(sdir / "members.json", members)

    return {
        "ok": True,
        "swarm_id": swarm_id,
        "worker": nm,
        "role": role,
        "mode": norm_mode,
        "engine": "uia",
        "brief_seq": brief_seq,
        "chat_title": captured_title,
        "worktree": wt_info["worktree"] if wt_info else None,
        "branch": wt_info["branch"] if wt_info else None,
        "spawned_headless": False,
        "spawned_in_desktop": spawned_ok,
        "desktop_result": ui_res,
        "worker_prompt": prompt if not spawned_ok or dry_run else None,
    }


def stop_worker(
    swarm_id: str,
    name: str,
    root: Path | None = None,
) -> dict[str, Any]:
    """Terminate a running headless Web2API worker process by its recorded PID."""
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    st = get_status(swarm_id, root=root)
    member = st["members"].get(nm)
    if not member:
        raise LookupError(f"Worker '{nm}' not found in swarm '{swarm_id}'")
    pid = int(member.get("worker_pid") or 0)
    if pid <= 0:
        return {"ok": False, "swarm_id": swarm_id, "worker": nm, "error": "No worker_pid recorded"}
    w2a = _import_web2api_worker()
    kill_res = w2a.stop_background_worker(pid)
    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        if nm in members:
            members[nm]["status"] = "stopped"
            members[nm]["worker_pid"] = None
            members[nm]["updated_at"] = _now_iso()
            _atomic_write_json(sdir / "members.json", members)
    return {"ok": bool(kill_res.get("ok")), "swarm_id": swarm_id, "worker": nm, "kill_result": kill_res}


def followup_worker(
    swarm_id: str,
    name: str,
    message: str,
    dry_run: bool = False,
    auto_respawn: bool = False,
    sender: str = "user",
    root: Path | None = None,
) -> dict[str, Any]:
    """Send a revision/follow-up directly into an existing worker's Gemini Desktop chat."""
    nm = _validate_member_name(name)
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")

    st = get_status(swarm_id, root=root)
    member = st["members"].get(nm)
    if not member:
        raise LookupError(f"Worker '{nm}' not found in swarm '{swarm_id}'")

    chat_title = (member.get("chat_title") or "").strip()
    role = member.get("role") or "worker"
    worker_mode = (member.get("mode") or member.get("engine") or "task").strip().lower()
    clean_sender = (sender or "user").strip() or "user"
    posted = post_message(
        swarm_id,
        sender=clean_sender,
        text=f"@{nm} {message.strip()}",
        channel="main",
        notify=False,
        root=root,
    )
    seq = posted["entry"]["seq"]
    followup_prompt = build_followup_prompt(swarm_id, nm, message, seq)

    # 0. Headless Web2API / omni_agent path: continue session JSON directly
    if worker_mode in ("web2api", "omni_agent"):
        ws_root = (member.get("worktree") or "").strip()
        if dry_run:
            w2a_res: dict[str, Any] = {"ok": True, "dry_run": True, "engine": worker_mode}
        else:
            try:
                w2a = _import_web2api_worker()
                w2a_res = w2a.spawn_background_worker(
                    swarm_id=swarm_id,
                    name=nm,
                    role=role,
                    prompt=f"(Follow-up #{seq}) {message.strip()}",
                    action="followup",
                    engine=worker_mode,
                    model=str(member.get("model") or ""),
                    account_id=str(member.get("account_id") or ""),
                    workspace_root=ws_root,
                    root=root,
                )
            except Exception as exc:
                w2a_res = {"ok": False, "error": str(exc)}
        ok = bool(w2a_res.get("ok"))
        with _swarm_lock(sdir):
            members = _read_json(sdir / "members.json", {})
            if nm in members:
                members[nm]["status"] = "working" if ok else "blocked"
                if w2a_res.get("pid"):
                    members[nm]["worker_pid"] = w2a_res["pid"]
                members[nm]["updated_at"] = _now_iso()
                _atomic_write_json(sdir / "members.json", members)
        return {
            "ok": ok,
            "swarm_id": swarm_id,
            "worker": nm,
            "seq": seq,
            "engine": worker_mode,
            "reused_session": True,
            "reused_chat": False,
            "worker_pid": w2a_res.get("pid"),
            "web2api_result": w2a_res,
        }

    # 1. Try reusing the existing sidebar chat first
    ui_res: dict[str, Any] = {}
    reused = False
    if chat_title:
        try:
            gd = _import_gemini_desktop()
            ui_res = gd.send_prompt(
                text=followup_prompt, chat_title=chat_title, dry_run=dry_run
            )
            reused = bool(ui_res.get("ok"))
        except Exception as exc:
            ui_res = {"ok": False, "error": str(exc)}
            reused = False

    if reused:
        with _swarm_lock(sdir):
            members = _read_json(sdir / "members.json", {})
            if nm in members:
                members[nm]["status"] = "waiting"
                members[nm]["updated_at"] = _now_iso()
                _atomic_write_json(sdir / "members.json", members)
        return {
            "ok": True,
            "swarm_id": swarm_id,
            "worker": nm,
            "seq": seq,
            "reused_chat": True,
            "chat_title": chat_title,
            "desktop_result": ui_res,
        }

    # 2. Optional fallback: spawn a fresh Tugas session referencing #seq
    if auto_respawn:
        respawn = spawn_worker_chat(
            swarm_id=swarm_id,
            name=nm,
            role=role,
            brief=f"(Lanjutan revisi Ref #{seq}) {message.strip()}",
            mode=member.get("mode") or "task",
            dry_run=dry_run,
            root=root,
        )
        return {
            "ok": bool(respawn.get("spawned_in_desktop")),
            "swarm_id": swarm_id,
            "worker": nm,
            "seq": seq,
            "reused_chat": False,
            "respawned": True,
            "previous_chat_error": ui_res.get("error") or "chat_title_missing",
            "respawn_result": respawn,
        }

    return {
        "ok": False,
        "swarm_id": swarm_id,
        "worker": nm,
        "seq": seq,
        "reused_chat": False,
        "chat_title": chat_title or None,
        "error": ui_res.get("error") or "chat_title belum tercatat di members.json",
        "fallback": "Pass auto_respawn=True or set chat_title via agy_swarm_join",
        "followup_prompt": followup_prompt,
    }


def build_coordinator_brief(swarm_id: str, user_goal: str, seq: int) -> str:
    """Wrap a user task into a self-contained /swarm Coordinator prompt for Gemini Desktop."""
    return (
        f"[SWARM COORDINATOR BRIEF]\n"
        f"swarm_id: {swarm_id}\n"
        f"role: coordinator\n"
        f"goal_seq: #{seq}\n\n"
        f"Permintaan pengguna:\n{user_goal.strip()}\n\n"
        f"Protokol wajib (gunakan MCP Antigravity Omni Bridge / agy-omni):\n"
        f"1. Panggil agy_read_global_rules() dan agy_read_skill(skill_name=\"bridge-mcp-agy\") terlebih dahulu agar patuh pada GEMINI.md, aturan global, dan SOP /swarm.\n"
        f"   Jika tugas melibatkan desain UI/web, panggil juga agy_read_skill(skill_name=\"emil-design-eng\").\n"
        f"2. JANGAN kerjakan seluruh kode sendirian — pecah pekerjaan independen (1 file = 1 pemilik) + minimal 1 verifier.\n"
        f"3. Spawn worker di mode Tugas via:\n"
        f"   agy_swarm_spawn(swarm_id=\"{swarm_id}\", name=\"<nama>\", role=\"<role>\", brief=\"...\", mode=\"task\")\n"
        f"   (Gunakan nama peran jelas agar avatar otomatis sesuai: writer/backend/frontend, verifier/qa, researcher/docs.)\n"
        f"4. Pantau lewat agy_swarm_wait(swarm_id=\"{swarm_id}\", name=\"coordinator\", since={seq}, timeout_sec=25) "
        f"dan agy_swarm_read_board(since=...). Ulangi wait bila timed_out=true.\n"
        f"5. Untuk revisi ke worker lama, gunakan agy_swarm_followup(swarm_id=\"{swarm_id}\", name=\"<nama>\", message=\"...\", auto_respawn=True).\n"
        f"6. Setelah semua terverifikasi dan locks kosong, lapor akhir via:\n"
        f"   agy_swarm_post(swarm_id=\"{swarm_id}\", sender=\"coordinator\", text=\"@all [done] <ringkasan hasil & bukti>\")\n"
    )


def dispatch_coordinator_prompt(
    swarm_id: str,
    message: str,
    channel: str = "main",
    mode: str = "task",
    model: str = "",
    thinking_level: str = "",
    account_id: str = "",
    max_steps: int = 12,
    dry_run: bool = False,
    capture_title_timeout: float = 18.0,
    root: Path | None = None,
) -> dict[str, Any]:
    """Send a user task from the Dashboard straight to the room's Coordinator.

    - If mode is 'web2api' or 'omni_agent': runs the headless Web2API worker
      (continuing sessions/<coordinator>.json if present, or starting a new turn).
    - Otherwise ('task'/'chat' Win UI): uses Gemini Desktop Windows UIA in
      forced 'Tugas' (task) mode.
    """
    sdir = get_swarm_dir(swarm_id, root=root)
    if not (sdir / "swarm.json").exists():
        raise FileNotFoundError(f"Swarm '{swarm_id}' not found")
    clean_msg = (message or "").strip()
    if not clean_msg:
        raise ValueError("Message text must not be empty")

    norm_mode = (mode or "task").strip().lower()
    st = get_status(swarm_id, root=root)
    coord_name = st["swarm"].get("coordinator") or "coordinator"
    coord_mem = st["members"].get(coord_name, {})
    existing_title = (coord_mem.get("chat_title") or "").strip()

    # Headless Web2API / omni_agent path
    if norm_mode in ("web2api", "omni_agent"):
        w2a_session = sdir / "sessions" / f"{coord_name}.json"
        has_session = w2a_session.is_file()
        if has_session:
            # Update mode/model on member before followup_worker runs
            with _swarm_lock(sdir):
                members = _read_json(sdir / "members.json", {})
                cm = members.get(coord_name, {"name": coord_name, "role": "coordinator", "last_seen_seq": 0})
                cm["mode"] = norm_mode
                cm["engine"] = norm_mode
                if model:
                    cm["model"] = model
                if account_id:
                    cm["account_id"] = account_id
                members[coord_name] = cm
                _atomic_write_json(sdir / "members.json", members)
            return followup_worker(
                swarm_id=swarm_id,
                name=coord_name,
                message=clean_msg,
                dry_run=dry_run,
                auto_respawn=False,
                root=root,
            )

        posted = post_message(
            swarm_id,
            sender="user",
            text=clean_msg,
            channel=channel or "main",
            notify=False,
            root=root,
        )
        seq = posted["entry"]["seq"]
        if dry_run:
            w2a_res: dict[str, Any] = {
                "ok": True,
                "dry_run": True,
                "engine": norm_mode,
                "model": model or None,
                "thinking_level": thinking_level or None,
            }
            spawned_ok = True
        else:
            try:
                w2a = _import_web2api_worker()
                w2a_res = w2a.spawn_background_worker(
                    swarm_id=swarm_id,
                    name=coord_name,
                    role="coordinator",
                    prompt=clean_msg,
                    action="run",
                    engine=norm_mode,
                    model=model,
                    account_id=account_id,
                    max_steps=max_steps,
                    root=root,
                )
                spawned_ok = bool(w2a_res.get("ok"))
            except Exception as exc:
                w2a_res = {"ok": False, "error": str(exc)}
                spawned_ok = False

        with _swarm_lock(sdir):
            members = _read_json(sdir / "members.json", {})
            cm = members.get(coord_name, {"name": coord_name, "role": "coordinator", "last_seen_seq": seq})
            cm["status"] = "working" if spawned_ok else "pending_manual_spawn"
            cm["mode"] = norm_mode
            cm["engine"] = norm_mode
            if model:
                cm["model"] = model
            if account_id:
                cm["account_id"] = account_id
            if w2a_res.get("pid"):
                cm["worker_pid"] = w2a_res["pid"]
            if w2a_res.get("log_file"):
                cm["log_file"] = w2a_res["log_file"]
            cm["updated_at"] = _now_iso()
            members[coord_name] = cm
            _atomic_write_json(sdir / "members.json", members)

        return {
            "ok": True,
            "swarm_id": swarm_id,
            "seq": seq,
            "launched_coordinator": spawned_ok,
            "spawned_headless": spawned_ok,
            "reused_chat": False,
            "mode": norm_mode,
            "engine": norm_mode,
            "model": model or None,
            "worker_pid": w2a_res.get("pid"),
            "log_file": w2a_res.get("log_file"),
            "web2api_result": w2a_res,
        }

    # Subsequent message -> ALWAYS stay in the existing Coordinator chat (never silently spawn a new one)
    if existing_title:
        return followup_worker(
            swarm_id=swarm_id,
            name=coord_name,
            message=clean_msg,
            dry_run=dry_run,
            auto_respawn=False,
            root=root,
        )

    # First launch -> wrap prompt, post once to board, spawn Coordinator in Tugas mode
    posted = post_message(
        swarm_id,
        sender=coord_name,
        text=f"[task] {clean_msg}",
        channel=channel or "main",
        notify=False,
        root=root,
    )
    seq = posted["entry"]["seq"]
    wrapped = build_coordinator_brief(swarm_id, clean_msg, seq)

    captured_title: str | None = None
    try:
        gd = _import_gemini_desktop()
        before_titles = _safe_list_chat_titles(gd, timeout=3.0) if not dry_run else []
        # Always enforce Gemini Desktop 'Tugas' (task) mode, never plain 'Obrolan' (chat)
        ui_res = gd.new_chat(prompt=wrapped, mode="task", send=True, dry_run=dry_run)
        spawned_ok = bool(ui_res.get("ok"))

        if spawned_ok and not dry_run and capture_title_timeout > 0:
            deadline = time.monotonic() + capture_title_timeout
            while time.monotonic() <= deadline:
                time.sleep(1.5)
                after_titles = _safe_list_chat_titles(gd, timeout=3.0)
                found = detect_new_chat_title(before_titles, after_titles)
                if found:
                    captured_title = found
                    break
    except Exception as exc:
        ui_res = {"ok": False, "error": str(exc)}
        spawned_ok = False

    with _swarm_lock(sdir):
        members = _read_json(sdir / "members.json", {})
        cm = members.get(coord_name, {"name": coord_name, "role": "coordinator", "last_seen_seq": seq})
        cm["status"] = "working" if spawned_ok else "pending_manual_spawn"
        cm["mode"] = mode
        if captured_title:
            cm["chat_title"] = captured_title
        cm["updated_at"] = _now_iso()
        members[coord_name] = cm
        _atomic_write_json(sdir / "members.json", members)

    return {
        "ok": True,
        "swarm_id": swarm_id,
        "seq": seq,
        "launched_coordinator": spawned_ok,
        "reused_chat": False,
        "chat_title": captured_title,
        "mode": mode,
        "desktop_result": ui_res,
        "coordinator_prompt": wrapped if not spawned_ok or dry_run else None,
    }
