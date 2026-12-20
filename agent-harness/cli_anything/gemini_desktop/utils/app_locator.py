"""Dynamic version-safe locator for Google Gemini Desktop on Windows.

Does NOT inspect app.asar, Config/keystore, or internal named pipes.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

A11Y_FLAG = "--force-renderer-accessibility"
LAUNCH_FLAGS = (
    "--force-renderer-accessibility",
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-backgrounding-occluded-windows",
)
_APP_DIR_RE = re.compile(r"^app-(\d+(?:\.\d+)*)$", re.IGNORECASE)


def get_gemini_install_root() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(local_app_data) / "Google" / "Gemini"


def parse_version_tuple(version_str: str) -> tuple[int, ...]:
    parts = [int(p) for p in version_str.split(".") if p.isdigit()]
    return tuple(parts) if parts else (0,)


def find_latest_gemini_exe(root: Path | None = None) -> tuple[str | None, Path | None]:
    """Return (version_str, path_to_Gemini_exe) from the newest app-* directory."""
    install_root = root or get_gemini_install_root()
    if not install_root.is_dir():
        return None, None

    candidates: list[tuple[tuple[int, ...], str, Path]] = []
    for entry in install_root.iterdir():
        if not entry.is_dir():
            continue
        m = _APP_DIR_RE.match(entry.name)
        if not m:
            continue
        exe = entry / "Gemini.exe"
        if exe.is_file():
            ver = m.group(1)
            candidates.append((parse_version_tuple(ver), ver, exe))

    if not candidates:
        fallback = install_root / "Gemini.exe"
        if fallback.is_file():
            return "launcher", fallback
        return None, None

    candidates.sort(key=lambda item: item[0], reverse=True)
    _, best_ver, best_exe = candidates[0]
    return best_ver, best_exe


def list_running_gemini_processes() -> list[dict[str, Any]]:
    """Query running Gemini.exe processes (PID, parent PID, command line)."""
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name='Gemini.exe'\" | "
        "Select-Object ProcessId, ParentProcessId, CommandLine | "
        "ConvertTo-Json -Compress"
    )
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=0x08000000,
        )
    except Exception:
        return []

    raw = (proc.stdout or "").strip()
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return []

    if isinstance(parsed, dict):
        parsed = [parsed]
    result: list[dict[str, Any]] = []
    for item in parsed:
        cmdline = item.get("CommandLine") or ""
        result.append(
            {
                "pid": int(item.get("ProcessId", 0)),
                "parent_pid": int(item.get("ParentProcessId", 0)),
                "is_main": "--type=" not in cmdline,
                "has_a11y_flag": A11Y_FLAG in cmdline,
                "command_line": cmdline,
            }
        )
    return result


def get_runtime_info() -> dict[str, Any]:
    """Summarize installed version and active Gemini.exe process state."""
    version, exe_path = find_latest_gemini_exe()
    procs = list_running_gemini_processes()
    main_procs = [p for p in procs if p["is_main"]]
    all_pids = [p["pid"] for p in procs]
    main_pid = main_procs[0]["pid"] if main_procs else None
    has_a11y = any(p["has_a11y_flag"] for p in main_procs) if main_procs else False

    return {
        "installed_version": version,
        "exe_path": str(exe_path) if exe_path else None,
        "running": len(procs) > 0,
        "process_count": len(procs),
        "main_pid": main_pid,
        "pids": all_pids,
        "has_a11y_flag": has_a11y,
    }
