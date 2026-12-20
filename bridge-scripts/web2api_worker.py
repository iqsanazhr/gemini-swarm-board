#!/usr/bin/env python3
"""Headless Web2API Worker Runner for Gemini Swarm Harness.

Connects swarm workers directly to a local `gemini-omni` Web2API Gateway
(OpenAI-compatible `/v1/chat/completions` and native `/v1/agent/run`) with
zero Windows UI Automation (no UI scan, no clipboard hijack, no window focus).

Uses only the Python standard library + `swarm_board.py`.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import swarm_board  # noqa: E402

DEFAULT_GATEWAY_URL = "http://127.0.0.1:8081"
DEFAULT_TIMEOUT_SEC = 120
DEFAULT_MAX_STEPS = 12
DEFAULT_STEP_DELAY_SEC = 2.0
SETTINGS_FILE = Path.home() / ".gemini" / "antigravity" / "scratch" / "gemini-desktop-swarm-settings.json"


def load_swarm_settings() -> dict[str, Any]:
    if SETTINGS_FILE.is_file():
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {}


def get_gateway_url(override: str = "") -> str:
    raw = (override or os.environ.get("GEMINI_OMNI_GATEWAY_URL") or DEFAULT_GATEWAY_URL).strip()
    return raw.rstrip("/")


def get_api_key(override: str = "") -> str:
    explicit = (override or os.environ.get("GEMINI_OMNI_API_KEY") or "").strip()
    if explicit:
        return explicit
    # Auto-read local gemini-omni secret-token.txt for seamless loopback auth (never printed/logged)
    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    tok_path = Path(local_app) / "GeminiOmni" / "secret-token.txt"
    if tok_path.is_file():
        try:
            return tok_path.read_text(encoding="utf-8").strip()
        except OSError:
            pass
    return ""


def get_default_model(override: str = "") -> str:
    return (override or os.environ.get("GEMINI_OMNI_DEFAULT_MODEL") or "").strip()


def _http_json(
    method: str,
    url: str,
    payload: dict[str, Any] | None = None,
    api_key: str = "",
    account_id: str = "",
    timeout: int = DEFAULT_TIMEOUT_SEC,
) -> tuple[int, Any]:
    headers: dict[str, str] = {
        "Accept": "application/json",
        "User-Agent": "Gemini-Swarm-Web2API/1.0",
    }
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if account_id:
        headers["x-omni-account-id"] = account_id

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {"error": raw or str(exc)}
        return exc.code, parsed


def check_gateway_health(
    base_url: str = "",
    api_key: str = "",
    timeout: int = 4,
) -> dict[str, Any]:
    url = get_gateway_url(base_url)
    key = get_api_key(api_key)
    try:
        status, data = _http_json("GET", f"{url}/", api_key=key, timeout=timeout)
        online = 200 <= status < 300
        models = list(data.get("models") or []) if isinstance(data, dict) else []
        return {
            "ok": online,
            "online": online,
            "url": url,
            "status_code": status,
            "name": data.get("name") if isinstance(data, dict) else None,
            "version": data.get("version") if isinstance(data, dict) else None,
            "account_tier": data.get("account_tier") if isinstance(data, dict) else None,
            "catalog_source": data.get("catalog_source") if isinstance(data, dict) else None,
            "models": models,
        }
    except Exception as exc:
        return {
            "ok": False,
            "online": False,
            "url": url,
            "error": str(exc),
            "models": [],
        }


def list_models(
    base_url: str = "",
    api_key: str = "",
    timeout: int = 6,
) -> dict[str, Any]:
    url = get_gateway_url(base_url)
    key = get_api_key(api_key)
    try:
        status, data = _http_json("GET", f"{url}/v1/models", api_key=key, timeout=timeout)
        if not (200 <= status < 300):
            return {"ok": False, "url": url, "status_code": status, "error": data, "models": []}
        items = data.get("data") or [] if isinstance(data, dict) else []
        model_ids = [str(m.get("id")) for m in items if isinstance(m, dict) and m.get("id")]
        return {
            "ok": True,
            "url": url,
            "account_tier": data.get("account_tier") if isinstance(data, dict) else None,
            "models": model_ids,
            "data": items,
        }
    except Exception as exc:
        return {"ok": False, "url": url, "error": str(exc), "models": []}


def _resolve_model(base_url: str, api_key: str, requested: str = "") -> str:
    if (requested or "").strip():
        return requested.strip()
    env_model = get_default_model()
    if env_model:
        return env_model
    info = check_gateway_health(base_url=base_url, api_key=api_key, timeout=4)
    if info.get("models"):
        return str(info["models"][0])
    return "gemini-2.5-flash"


def session_path(swarm_id: str, name: str, root: Path | None = None) -> Path:
    sdir = swarm_board.get_swarm_dir(swarm_id, root=root)
    return sdir / "sessions" / f"{swarm_board._validate_member_name(name)}.json"


def log_path(swarm_id: str, name: str, root: Path | None = None) -> Path:
    sdir = swarm_board.get_swarm_dir(swarm_id, root=root)
    return sdir / "logs" / f"{swarm_board._validate_member_name(name)}.log"


def load_session(swarm_id: str, name: str, root: Path | None = None) -> list[dict[str, Any]]:
    sp = session_path(swarm_id, name, root=root)
    if not sp.is_file():
        return []
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
        msgs = data.get("messages")
        return msgs if isinstance(msgs, list) else []
    except Exception:
        return []


def save_session(
    swarm_id: str,
    name: str,
    messages: list[dict[str, Any]],
    meta: dict[str, Any] | None = None,
    root: Path | None = None,
) -> Path:
    sp = session_path(swarm_id, name, root=root)
    sp.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "swarm_id": swarm_id,
        "name": swarm_board._validate_member_name(name),
        "updated_at": swarm_board._now_iso(),
        "messages": messages,
    }
    if meta:
        payload["meta"] = meta
    sp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return sp


def build_system_prompt(
    swarm_id: str,
    name: str,
    role: str,
    workspace_root: str = "",
) -> str:
    ws_note = (
        f"\nWorkspace root (isolated): {workspace_root}\n"
        f"Always keep file operations and commands scoped to this directory."
        if workspace_root
        else ""
    )
    return (
        f"You are headless worker '{name}' (role: {role}) in swarm '{swarm_id}'.{ws_note}\n"
        "Use the provided tools directly to collaborate on the shared swarm board:\n"
        "1. Call `swarm_task` early to publish your step-by-step plan and update progress.\n"
        "2. Before editing any file, call `swarm_lock`; after editing, call `swarm_unlock`.\n"
        "3. Use `swarm_read_board` when you need context from other workers (reference #seq).\n"
        "4. When finished, call `swarm_post` with text starting with `@coordinator [done] <concise summary & evidence>`.\n"
        "5. If blocked, call `swarm_post` with text starting with `@coordinator [blocker] <reason>`.\n"
        "Keep answers concise and action-oriented."
    )


def get_tool_schemas() -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": "swarm_task",
                "description": "Update this worker's live task checklist shown on the Swarm Board.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "tasks": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "title": {"type": "string"},
                                    "status": {
                                        "type": "string",
                                        "enum": ["pending", "in_progress", "done", "blocked", "skipped"],
                                    },
                                },
                                "required": ["title", "status"],
                            },
                        },
                        "current_task": {"type": "string"},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "swarm_post",
                "description": "Post a message to the shared swarm board (#seq, @mentions, [done], [blocker]).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "channel": {"type": "string"},
                    },
                    "required": ["text"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "swarm_read_board",
                "description": "Read messages posted to the swarm board after sequence number `since`.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "since": {"type": "integer"},
                        "channel": {"type": "string"},
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "swarm_lock",
                "description": "Acquire an advisory file lock before editing a file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "note": {"type": "string"},
                    },
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "swarm_unlock",
                "description": "Release an advisory file lock held by this worker.",
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Read a text file with line numbers.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "start_line": {"type": "integer"},
                        "end_line": {"type": "integer"},
                    },
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Create or overwrite a text file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "content": {"type": "string"},
                    },
                    "required": ["path", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "edit_file",
                "description": "Replace an exact text block in a file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "target_text": {"type": "string"},
                        "replacement_text": {"type": "string"},
                    },
                    "required": ["path", "target_text", "replacement_text"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_dir",
                "description": "List entries inside a directory.",
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_command",
                "description": "Execute a local PowerShell command (scoped to workspace if configured).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string"},
                        "timeout_seconds": {"type": "integer"},
                    },
                    "required": ["command"],
                },
            },
        },
    ]


def _resolve_scoped_path(raw_path: str, workspace_root: str = "") -> Path:
    p = Path(raw_path).expanduser()
    if not p.is_absolute() and workspace_root:
        p = Path(workspace_root) / p
    resolved = p.resolve()
    if workspace_root:
        ws = Path(workspace_root).expanduser().resolve()
        try:
            resolved.relative_to(ws)
        except ValueError as exc:
            raise PermissionError(f"Path '{resolved}' is outside workspace root '{ws}'") from exc
    return resolved


def execute_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    swarm_id: str,
    name: str,
    workspace_root: str = "",
    root: Path | None = None,
) -> dict[str, Any]:
    try:
        if tool_name == "swarm_task":
            return swarm_board.update_worker_tasks(
                swarm_id=swarm_id,
                name=name,
                tasks=arguments.get("tasks"),
                current_task=arguments.get("current_task"),
                root=root,
            )
        if tool_name == "swarm_post":
            return swarm_board.post_message(
                swarm_id=swarm_id,
                sender=name,
                text=str(arguments.get("text") or ""),
                channel=str(arguments.get("channel") or "main"),
                notify=False,
                root=root,
            )
        if tool_name == "swarm_read_board":
            return swarm_board.read_board(
                swarm_id=swarm_id,
                since=int(arguments.get("since") or 0),
                channel=str(arguments.get("channel") or "main"),
                root=root,
            )
        if tool_name == "swarm_lock":
            return swarm_board.acquire_lock(
                swarm_id=swarm_id,
                name=name,
                path=str(arguments.get("path") or ""),
                note=str(arguments.get("note") or ""),
                root=root,
            )
        if tool_name == "swarm_unlock":
            return swarm_board.release_lock(
                swarm_id=swarm_id,
                name=name,
                path=str(arguments.get("path") or ""),
                root=root,
            )
        if tool_name == "read_file":
            target = _resolve_scoped_path(str(arguments["path"]), workspace_root)
            if not target.is_file():
                return {"ok": False, "error": f"File not found: {target}"}
            lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
            start = max(1, int(arguments.get("start_line") or 1))
            end = min(len(lines), int(arguments.get("end_line") or 300))
            content = "\n".join(f"{i}: {lines[i - 1]}" for i in range(start, end + 1))
            return {"ok": True, "path": str(target), "total_lines": len(lines), "content": content}
        if tool_name == "write_file":
            target = _resolve_scoped_path(str(arguments["path"]), workspace_root)
            target.parent.mkdir(parents=True, exist_ok=True)
            content = str(arguments.get("content") or "")
            target.write_text(content, encoding="utf-8")
            return {"ok": True, "path": str(target), "bytes": len(content.encode("utf-8"))}
        if tool_name == "edit_file":
            target = _resolve_scoped_path(str(arguments["path"]), workspace_root)
            if not target.is_file():
                return {"ok": False, "error": f"File not found: {target}"}
            original = target.read_text(encoding="utf-8")
            old = str(arguments["target_text"])
            new = str(arguments["replacement_text"])
            count = original.count(old)
            if count == 0:
                return {"ok": False, "error": "target_text not found"}
            target.write_text(original.replace(old, new), encoding="utf-8")
            return {"ok": True, "path": str(target), "replaced": count}
        if tool_name == "list_dir":
            target = _resolve_scoped_path(str(arguments["path"]), workspace_root)
            if not target.is_dir():
                return {"ok": False, "error": f"Directory not found: {target}"}
            entries = [
                {"name": e.name, "type": "dir" if e.is_dir() else "file"}
                for e in sorted(target.iterdir())
            ][:150]
            return {"ok": True, "path": str(target), "entries": entries}
        if tool_name == "run_command":
            cwd = str(Path(workspace_root).expanduser().resolve()) if workspace_root else os.getcwd()
            timeout = max(1, min(int(arguments.get("timeout_seconds") or 60), 180))
            shell_cmd = (
                ["powershell.exe", "-NoProfile", "-Command", str(arguments["command"])]
                if os.name == "nt"
                else ["sh", "-c", str(arguments["command"])]
            )
            proc = subprocess.run(
                shell_cmd,
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                creationflags=(0x08000000 if os.name == "nt" else 0),
            )
            return {
                "ok": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": proc.stdout[-8000:],
                "stderr": proc.stderr[-4000:],
            }
        return {"ok": False, "error": f"Unknown tool: {tool_name}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def _parse_tool_args(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str) and raw.strip():
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


def run_worker_turn(
    swarm_id: str,
    name: str,
    role: str,
    prompt: str,
    *,
    engine: str = "web2api",
    base_url: str = "",
    api_key: str = "",
    model: str = "",
    account_id: str = "",
    workspace_root: str = "",
    max_steps: int = DEFAULT_MAX_STEPS,
    step_delay_sec: float | None = None,
    timeout: int = DEFAULT_TIMEOUT_SEC,
    reset_session: bool = False,
    root: Path | None = None,
) -> dict[str, Any]:
    """Execute a worker turn against gemini-omni Web2API Gateway."""
    nm = swarm_board._validate_member_name(name)
    url = get_gateway_url(base_url)
    key = get_api_key(api_key)
    chosen_model = _resolve_model(url, key, model)
    if step_delay_sec is None:
        cfg = load_swarm_settings()
        try:
            delay = max(0.0, float(cfg.get("step_delay_sec", DEFAULT_STEP_DELAY_SEC)))
        except (TypeError, ValueError):
            delay = DEFAULT_STEP_DELAY_SEC
    else:
        delay = max(0.0, float(step_delay_sec))

    # Mark worker as working
    swarm_board.join_swarm(swarm_id, nm, role=role, root=root)

    if engine == "omni_agent":
        try:
            payload: dict[str, Any] = {
                "prompt": f"{build_system_prompt(swarm_id, nm, role, workspace_root)}\n\n{prompt}",
                "model": chosen_model,
                "max_steps": max(1, int(max_steps)),
            }
            if account_id:
                payload["account_id"] = account_id
            status, data = _http_json(
                "POST",
                f"{url}/v1/agent/run",
                payload=payload,
                api_key=key,
                account_id=account_id,
                timeout=timeout,
            )
            if not (200 <= status < 300):
                raise RuntimeError(f"Gateway /v1/agent/run HTTP {status}: {data}")
            answer = str(data.get("output") or data.get("content") or data.get("result") or data)
            messages = [] if reset_session else load_session(swarm_id, nm, root=root)
            messages.append({"role": "user", "content": prompt})
            messages.append({"role": "assistant", "content": answer})
            sp = save_session(
                swarm_id,
                nm,
                messages,
                meta={"engine": engine, "model": chosen_model, "gateway_url": url},
                root=root,
            )
            swarm_board.post_message(
                swarm_id,
                sender=nm,
                text=f"@coordinator [done] {answer[:600]}",
                root=root,
            )
            return {
                "ok": True,
                "engine": engine,
                "model": chosen_model,
                "steps": 1,
                "session_file": str(sp),
                "final_text": answer,
            }
        except Exception as exc:
            swarm_board.post_message(
                swarm_id,
                sender=nm,
                text=f"@coordinator [blocker] omni_agent error: {exc}",
                root=root,
            )
            return {"ok": False, "engine": engine, "error": str(exc)}

    messages = [] if reset_session else load_session(swarm_id, nm, root=root)
    if not messages:
        messages.append(
            {
                "role": "system",
                "content": build_system_prompt(swarm_id, nm, role, workspace_root),
            }
        )
    messages.append({"role": "user", "content": prompt})

    tools = get_tool_schemas()
    posted_done = False
    final_text = ""
    steps_run = 0

    try:
        for step in range(1, max(1, int(max_steps)) + 1):
            if step > 1 and delay > 0:
                time.sleep(delay)
            steps_run = step
            payload = {
                "model": chosen_model,
                "messages": messages,
                "tools": tools,
                "tool_choice": "auto",
                "stream": False,
            }
            status, data = _http_json(
                "POST",
                f"{url}/v1/chat/completions",
                payload=payload,
                api_key=key,
                account_id=account_id,
                timeout=timeout,
            )
            if status == 429:
                raise RuntimeError(
                    "HTTP 429 rate limit reached — stopped safely without retry. "
                    "Tunggu cooldown akun atau kurangi frekuensi/concurrency."
                )
            if not (200 <= status < 300):
                raise RuntimeError(f"Gateway HTTP {status}: {data}")

            choices = data.get("choices") or []
            if not choices:
                raise RuntimeError(f"Gateway returned no choices: {data}")
            msg = choices[0].get("message") or {}
            tool_calls = msg.get("tool_calls") or []
            content = str(msg.get("content") or "")
            reasoning = str(msg.get("reasoning_content") or msg.get("reasoning") or "")

            assistant_entry: dict[str, Any] = {"role": "assistant", "content": content}
            if reasoning:
                assistant_entry["reasoning_content"] = reasoning
            if tool_calls:
                assistant_entry["tool_calls"] = tool_calls
            messages.append(assistant_entry)

            if not tool_calls:
                final_text = content
                break

            for tc in tool_calls:
                tc_id = str(tc.get("id") or f"call_{step}")
                fn = tc.get("function") or {}
                fn_name = str(fn.get("name") or "")
                try:
                    swarm_board.update_worker_tasks(
                        swarm_id=swarm_id,
                        name=name,
                        current_task=f"tool: {fn_name}",
                        root=root,
                    )
                except Exception:
                    pass
                fn_args = _parse_tool_args(fn.get("arguments"))
                res = execute_tool(
                    fn_name,
                    fn_args,
                    swarm_id=swarm_id,
                    name=nm,
                    workspace_root=workspace_root,
                    root=root,
                )
                if fn_name == "swarm_post":
                    posted_txt = str(fn_args.get("text") or "")
                    if swarm_board._detect_status_tag(posted_txt) in ("done", "blocker"):
                        posted_done = True
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc_id,
                        "name": fn_name,
                        "content": json.dumps(res, ensure_ascii=False)[:12000],
                    }
                )

        sp = save_session(
            swarm_id,
            nm,
            messages,
            meta={"engine": engine, "model": chosen_model, "gateway_url": url},
            root=root,
        )
        if not posted_done:
            raw_summary = (final_text or "Completed tool steps.").strip()[:600]
            _low = raw_summary.lower()
            is_gemini_err = (
                "i encountered an error doing what you asked" in _low
                or "something went wrong. please try again" in _low
            )
            if is_gemini_err:
                swarm_board.post_message(
                    swarm_id,
                    sender=nm,
                    text=(
                        f"@coordinator [blocker] Gemini Web mengembalikan error sementara "
                        f"(\"{raw_summary}\"). Coba kirim ulang, ganti model (mis. Auto / 4 Neon), "
                        f"atau klik Sync ulang akun di ekstensi Edge."
                    ),
                    root=root,
                )
            else:
                swarm_board.post_message(
                    swarm_id,
                    sender=nm,
                    text=f"@coordinator [done] {raw_summary}",
                    root=root,
                )
        return {
            "ok": True,
            "engine": engine,
            "model": chosen_model,
            "steps": steps_run,
            "session_file": str(sp),
            "final_text": final_text,
            "posted_done": posted_done,
        }
    except Exception as exc:
        save_session(
            swarm_id,
            nm,
            messages,
            meta={"engine": engine, "model": chosen_model, "gateway_url": url, "error": str(exc)},
            root=root,
        )
        swarm_board.post_message(
            swarm_id,
            sender=nm,
            text=f"@coordinator [blocker] web2api error: {exc}",
            root=root,
        )
        return {
            "ok": False,
            "engine": engine,
            "model": chosen_model,
            "steps": steps_run,
            "error": str(exc),
        }


def spawn_background_worker(
    swarm_id: str,
    name: str,
    role: str,
    prompt: str,
    *,
    action: str = "run",
    engine: str = "web2api",
    base_url: str = "",
    model: str = "",
    account_id: str = "",
    workspace_root: str = "",
    max_steps: int = DEFAULT_MAX_STEPS,
    root: Path | None = None,
) -> dict[str, Any]:
    """Launch web2api_worker.py as a detached background process."""
    lp = log_path(swarm_id, name, root=root)
    lp.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(Path(__file__).resolve()),
        action,
        "--swarm-id",
        swarm_id,
        "--name",
        name,
        "--role",
        role,
        "--prompt",
        prompt,
        "--engine",
        engine,
        "--max-steps",
        str(max_steps),
    ]
    if base_url:
        cmd.extend(["--base-url", base_url])
    if model:
        cmd.extend(["--model", model])
    if account_id:
        cmd.extend(["--account-id", account_id])
    if workspace_root:
        cmd.extend(["--workspace-root", workspace_root])
    if root is not None:
        cmd.extend(["--swarm-root", str(root)])

    creationflags = (0x08000000 | 0x00000200) if os.name == "nt" else 0
    with lp.open("a", encoding="utf-8") as lf:
        lf.write(f"\n--- [{swarm_board._now_iso()}] {action} ({engine}) ---\n")
        proc = subprocess.Popen(
            cmd,
            stdout=lf,
            stderr=lf,
            stdin=subprocess.DEVNULL,
            creationflags=creationflags,
            close_fds=(os.name != "nt"),
        )
    return {"ok": True, "pid": proc.pid, "log_file": str(lp)}


def stop_background_worker(pid: int) -> dict[str, Any]:
    if not pid or pid <= 0:
        return {"ok": False, "error": "Invalid PID"}
    if os.name == "nt":
        proc = subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True,
            text=True,
            check=False,
            creationflags=0x08000000,
        )
        return {
            "ok": proc.returncode == 0,
            "pid": pid,
            "output": (proc.stdout or proc.stderr).strip(),
        }
    try:
        os.kill(pid, signal.SIGTERM)
        return {"ok": True, "pid": pid}
    except OSError as exc:
        return {"ok": False, "pid": pid, "error": str(exc)}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Headless Web2API Worker Runner")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_health = sub.add_parser("health", help="Check gemini-omni gateway status")
    p_health.add_argument("--base-url", default="")

    p_models = sub.add_parser("models", help="List available models from gateway")
    p_models.add_argument("--base-url", default="")

    for name in ("run", "followup"):
        sp = sub.add_parser(name, help=f"Execute worker {name} turn")
        sp.add_argument("--swarm-id", required=True)
        sp.add_argument("--name", required=True)
        sp.add_argument("--role", default="worker")
        sp.add_argument("--prompt", "--message", dest="prompt", required=True)
        sp.add_argument("--engine", default="web2api", choices=["web2api", "omni_agent"])
        sp.add_argument("--base-url", default="")
        sp.add_argument("--model", default="")
        sp.add_argument("--account-id", default="")
        sp.add_argument("--workspace-root", default="")
        sp.add_argument("--max-steps", type=int, default=DEFAULT_MAX_STEPS)
        sp.add_argument("--swarm-root", default="")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.cmd == "health":
        res = check_gateway_health(base_url=args.base_url)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("ok") else 1
    if args.cmd == "models":
        res = list_models(base_url=args.base_url)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("ok") else 1

    root = Path(args.swarm_root) if args.swarm_root else None
    res = run_worker_turn(
        swarm_id=args.swarm_id,
        name=args.name,
        role=args.role,
        prompt=args.prompt,
        engine=args.engine,
        base_url=args.base_url,
        model=args.model,
        account_id=args.account_id,
        workspace_root=args.workspace_root,
        max_steps=args.max_steps,
        reset_session=(args.cmd == "run"),
        root=root,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
