"""High-level orchestration API for Gemini Desktop CLI."""

from __future__ import annotations

import subprocess
import time
from typing import Any
from xml.sax.saxutils import escape as xml_escape

from cli_anything.gemini_desktop.utils import app_locator, uia_driver


def get_status(window_timeout: float = 2.0, web_timeout: float = 2.0) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    ui = (
        uia_driver.inspect_ui_snapshot(
            pids=rt["pids"] or None,
            window_timeout=window_timeout,
            web_timeout=web_timeout,
        )
        if rt["running"]
        else {
            "window_found": False,
            "hwnd": None,
            "web_area_ready": False,
            "descendant_count": 0,
            "has_new_chat": False,
            "has_prompt_edit": False,
            "chat_count": 0,
        }
    )
    return {
        "ok": True,
        "runtime": rt,
        "ui": ui,
        "ready_for_automation": bool(
            rt["running"]
            and ui.get("web_area_ready")
            and (ui.get("has_new_chat") or ui.get("has_prompt_edit"))
        ),
    }


def _stop_running_gemini() -> None:
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-Process -Name Gemini, GeminiAppLauncher, GeminiConnector -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue",
        ],
        capture_output=True,
        text=True,
        timeout=10,
        creationflags=0x08000000,
    )
    time.sleep(2.0)


def _apply_auto_ghost() -> None:
    """Hide Gemini Desktop right after (re)launch when auto-ghost preference is ON."""
    try:
        if uia_driver.get_auto_ghost():
            set_ghost_mode(True, persist=False)
    except Exception:
        pass


def launch_desktop(
    force_restart: bool = False, wait_ready: bool = True, timeout: float = 25.0
) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    if rt["running"] and not force_restart:
        if rt["has_a11y_flag"]:
            ui = (
                uia_driver.inspect_ui_snapshot(
                    pids=rt["pids"], window_timeout=3.0, web_timeout=5.0
                )
                if wait_ready
                else {}
            )
            return {
                "ok": True,
                "launched": False,
                "reason": "already_running_with_a11y",
                "runtime": rt,
                "ui": ui,
            }
        raise RuntimeError(
            "Gemini Desktop is already running without --force-renderer-accessibility. "
            "Pass --force-restart to relaunch it cleanly with accessibility enabled."
        )

    if rt["running"] and force_restart:
        _stop_running_gemini()

    version, exe_path = app_locator.find_latest_gemini_exe()
    if not exe_path:
        raise FileNotFoundError(
            "Gemini Desktop executable not found under %LOCALAPPDATA%\\Google\\Gemini"
        )

    # Use detached Windows launch with anti-throttling flags so background UIA stays responsive
    subprocess.Popen(
        [str(exe_path), *app_locator.LAUNCH_FLAGS],
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
        close_fds=True,
    )

    deadline = time.monotonic() + timeout
    if wait_ready:
        time.sleep(2.0)
        while time.monotonic() <= deadline:
            cur = app_locator.get_runtime_info()
            if cur["running"]:
                ui = uia_driver.inspect_ui_snapshot(
                    pids=cur["pids"], window_timeout=2.0, web_timeout=2.0
                )
                if ui.get("web_area_ready"):
                    _apply_auto_ghost()
                    return {
                        "ok": True,
                        "launched": True,
                        "version": version,
                        "exe_path": str(exe_path),
                        "runtime": cur,
                        "ui": ui,
                    }
            time.sleep(1.0)

    final_rt = app_locator.get_runtime_info()
    return {
        "ok": True,
        "launched": True,
        "version": version,
        "exe_path": str(exe_path),
        "runtime": final_rt,
        "warning": "Launched, but RootWebArea did not become ready within timeout"
        if wait_ready
        else None,
    }


def list_chats(filter_text: str | None = None, timeout: float = 15.0) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    if not rt["running"]:
        raise RuntimeError("Gemini Desktop is not running")
    chats = uia_driver.list_chats_uia(
        pids=rt["pids"] or None, filter_text=filter_text, timeout=timeout
    )
    return {"ok": True, "count": len(chats), "chats": chats}


def new_chat(
    prompt: str | None = None,
    mode: str | None = None,
    send: bool = True,
    dry_run: bool = False,
    timeout: float = 15.0,
) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    if not rt["running"]:
        raise RuntimeError("Gemini Desktop is not running")
    res = uia_driver.open_new_chat_uia(
        pids=rt["pids"] or None,
        prompt=prompt,
        mode=mode,
        send=send,
        dry_run=dry_run,
        timeout=timeout,
    )
    return {"ok": True, **res}


def switch_chat(
    title: str, exact: bool = False, timeout: float = 15.0
) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    if not rt["running"]:
        raise RuntimeError("Gemini Desktop is not running")
    res = uia_driver.switch_chat_uia(
        title=title, pids=rt["pids"] or None, exact=exact, timeout=timeout
    )
    return {"ok": True, **res}


def send_prompt(
    text: str,
    chat_title: str | None = None,
    dry_run: bool = False,
    timeout: float = 15.0,
) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    if not rt["running"]:
        raise RuntimeError("Gemini Desktop is not running")
    res = uia_driver.send_prompt_uia(
        text=text,
        chat_title=chat_title,
        pids=rt["pids"] or None,
        dry_run=dry_run,
        timeout=timeout,
    )
    return {"ok": True, **res}


def read_visible(max_chars: int = 4000, timeout: float = 15.0) -> dict[str, Any]:
    rt = app_locator.get_runtime_info()
    if not rt["running"]:
        raise RuntimeError("Gemini Desktop is not running")
    res = uia_driver.read_visible_text_uia(
        pids=rt["pids"] or None, max_chars=max_chars, timeout=timeout
    )
    return {"ok": True, **res}


def set_ghost_mode(enabled: bool | None = None, persist: bool = True) -> dict[str, Any]:
    """Enable, disable, or query invisible click-through Ghost Mode for Gemini Desktop.

    enabled=True/False also persists the 'auto ghost' preference (default behaviour of
    every spawn/follow-up/send), so the window stays hidden across automation runs.
    """
    import uiautomation as auto

    rt = app_locator.get_runtime_info()
    if not rt["running"]:
        raise RuntimeError("Gemini Desktop is not running")
    with auto.UIAutomationInitializerInThread():
        win = uia_driver.find_main_window(pids=rt["pids"] or None, timeout=4.0)
        if win is None:
            raise RuntimeError("Gemini Desktop window not found")
        hwnd = int(win.NativeWindowHandle or 0)
        if enabled is None:
            return {
                "ok": True,
                "hwnd": hwnd,
                "ghost": uia_driver.is_ghost_mode(hwnd),
                "auto_ghost": uia_driver.get_auto_ghost(),
            }
        res = uia_driver.set_ghost_mode(hwnd, enabled)
        if persist:
            uia_driver.set_auto_ghost(enabled)
        return {"ok": True, **res, "auto_ghost": uia_driver.get_auto_ghost()}


def notify(title: str, message: str) -> dict[str, Any]:
    """Show a non-blocking Windows Toast Notification (best-effort)."""
    safe_title = xml_escape(title[:120])
    safe_msg = xml_escape(message[:240])
    ps_script = f"""
try {{
  [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
  [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
  $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
  $xml.LoadXml('<toast><visual><binding template="ToastGeneric"><text>{safe_title}</text><text>{safe_msg}</text></binding></visual></toast>')
  $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
  [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Gemini Desktop Swarm').Show($toast)
  Write-Output 'TOAST_OK'
}} catch {{
  Write-Output ('TOAST_ERR: ' + $_.Exception.Message)
}}
"""
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=0x08000000,
        )
        ok = "TOAST_OK" in (proc.stdout or "")
        return {"ok": ok, "detail": (proc.stdout or proc.stderr).strip()}
    except Exception as exc:
        return {"ok": False, "detail": str(exc)}
