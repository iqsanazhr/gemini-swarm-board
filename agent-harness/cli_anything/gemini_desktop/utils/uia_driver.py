"""Windows UI Automation driver for Google Gemini Desktop.

Uses the documented Chromium --force-renderer-accessibility flag and standard
Windows UI Automation (uiautomation 2.x). Does not modify app binaries, touch
Config/keystore, or probe undocumented internal IPC named pipes.
"""

from __future__ import annotations

import ctypes
import json
import os
import time
from ctypes import wintypes
from pathlib import Path
from typing import Any

# Multi-language selector table (Indonesian + English)
NEW_CHAT_NAMES = (
    "percakapan baru",
    "gemini - percakapan baru",
    "new chat",
    "gemini - new chat",
)

MODE_BUTTON_NAMES: dict[str, tuple[str, ...]] = {
    "task": ("tugas", "task", "tasks"),
    "chat": ("obrolan", "chat"),
}

SEND_BUTTON_NAMES = (
    "kirim pesan",
    "send message",
    "send",
)

NAV_EXCLUSION_NAMES = frozenset(
    {
        # Indonesian UI
        "gemini - percakapan baru",
        "percakapan baru",
        "koleksi",
        "gambar",
        "dijadwalkan",
        "sesuaikan",
        "notebook baru",
        "telusuri percakapan",
        "tutup sidebar",
        "buka sidebar",
        "opsi lainnya",
        "filter",
        "setelan",
        "bantuan",
        "aktivitas",
        "gem",
        "gems",
        # English UI
        "gemini - new chat",
        "new chat",
        "library",
        "my stuff",
        "images",
        "scheduled",
        "customize",
        "new notebook",
        "search chats",
        "search for chats",
        "close sidebar",
        "open sidebar",
        "more options",
        "settings",
        "help",
        "activity",
        "explore gems",
        # Window chrome
        "minimize",
        "maximize",
        "restore",
        "close",
    }
)

NAV_EXCLUSION_PREFIXES = (
    "opsi lainnya untuk ",
    "more options for ",
    "luaskan/ciutkan ",
    "expand/collapse ",
)

# Win32 window/clipboard constants (64-bit safe)
_CF_UNICODETEXT = 13
_GMEM_MOVEABLE = 0x0002
_GWL_EXSTYLE = -20
_WS_EX_LAYERED = 0x00080000
_WS_EX_TRANSPARENT = 0x00000020
_LWA_ALPHA = 0x00000002
_HWND_BOTTOM = 1
_SWP_NOMOVE = 0x0002
_SWP_NOSIZE = 0x0001
_SWP_NOACTIVATE = 0x0010


def _user32_win_api():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.argtypes = []
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.SetLayeredWindowAttributes.argtypes = [
        wintypes.HWND,
        wintypes.COLORREF,
        ctypes.c_ubyte,
        wintypes.DWORD,
    ]
    user32.SetLayeredWindowAttributes.restype = wintypes.BOOL
    user32.GetLayeredWindowAttributes.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.COLORREF),
        ctypes.POINTER(ctypes.c_ubyte),
        ctypes.POINTER(wintypes.DWORD),
    ]
    user32.SetLayeredWindowAttributes.restype = wintypes.BOOL
    user32.GetLayeredWindowAttributes.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_uint,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    return user32


def is_ghost_mode(hwnd: int) -> bool:
    if not hwnd:
        return False
    user32 = _user32_win_api()
    ex = user32.GetWindowLongPtrW(hwnd, _GWL_EXSTYLE)
    if not (ex & _WS_EX_LAYERED):
        return False
    key = wintypes.COLORREF(0)
    alpha = ctypes.c_ubyte(255)
    flags = wintypes.DWORD(0)
    if not user32.GetLayeredWindowAttributes(hwnd, ctypes.byref(key), ctypes.byref(alpha), ctypes.byref(flags)):
        return False
    return alpha.value <= 5


_SETTINGS_FILE = Path.home() / ".gemini" / "antigravity" / "scratch" / "gemini-desktop-swarm-settings.json"


def get_auto_ghost() -> bool:
    """Persisted preference: automatically hide Gemini Desktop (Ghost Mode) during automation. Default ON."""
    if os.environ.get("GEMINI_SWARM_AUTO_GHOST", "").strip() in ("0", "false", "off"):
        return False
    try:
        data = json.loads(_SETTINGS_FILE.read_text(encoding="utf-8"))
        return bool(data.get("auto_ghost", True))
    except Exception:
        return True


def set_auto_ghost(enabled: bool) -> None:
    try:
        _SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        try:
            data = json.loads(_SETTINGS_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
        data["auto_ghost"] = bool(enabled)
        _SETTINGS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def ensure_auto_ghost(hwnd: int) -> bool:
    """If auto-ghost is enabled and the window is visible, hide it (alpha=1) before any UIA action. Returns ghost state."""
    if not hwnd:
        return False
    if is_ghost_mode(hwnd):
        return True
    if get_auto_ghost():
        try:
            set_ghost_mode(hwnd, True)
            return True
        except Exception:
            return False
    return False


def set_ghost_mode(hwnd: int, enabled: bool) -> dict[str, Any]:
    """Toggle invisible click-through Ghost Mode (alpha=1 + HWND_BOTTOM) on Gemini Desktop.

    Keeps Chromium rendering & UIA tree alive without jumping Virtual Desktops or
    covering the user's active workspace.
    """
    if not hwnd:
        raise ValueError("Invalid window handle (hwnd=0)")
    user32 = _user32_win_api()
    ex = user32.GetWindowLongPtrW(hwnd, _GWL_EXSTYLE)
    if enabled:
        # Apply transparency BEFORE showing to avoid a visible flash
        new_ex = ex | _WS_EX_LAYERED | _WS_EX_TRANSPARENT
        user32.SetWindowLongPtrW(hwnd, _GWL_EXSTYLE, new_ex)
        user32.SetLayeredWindowAttributes(hwnd, 0, 1, _LWA_ALPHA)
        user32.ShowWindow(hwnd, 4)  # SW_SHOWNOACTIVATE (ensure not minimized!)
        user32.SetWindowPos(
            hwnd, _HWND_BOTTOM, 0, 0, 0, 0, _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOACTIVATE
        )
        return {"hwnd": int(hwnd), "ghost": True, "alpha": 1}
    else:
        new_ex = ex & ~_WS_EX_TRANSPARENT
        user32.SetWindowLongPtrW(hwnd, _GWL_EXSTYLE, new_ex)
        if new_ex & _WS_EX_LAYERED:
            user32.SetLayeredWindowAttributes(hwnd, 0, 255, _LWA_ALPHA)
            user32.SetWindowLongPtrW(hwnd, _GWL_EXSTYLE, new_ex & ~_WS_EX_LAYERED)
        return {"hwnd": int(hwnd), "ghost": False, "alpha": 255}


def _save_foreground_hwnd() -> int:
    try:
        hwnd = _user32_win_api().GetForegroundWindow()
        return int(hwnd) if hwnd else 0
    except Exception:
        return 0


def _restore_foreground_hwnd(prev_hwnd: int, target_hwnd: int, was_ghost: bool) -> None:
    try:
        user32 = _user32_win_api()
        if was_ghost and target_hwnd:
            user32.SetWindowPos(
                target_hwnd, _HWND_BOTTOM, 0, 0, 0, 0, _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOACTIVATE
            )
        if prev_hwnd and prev_hwnd != target_hwnd:
            user32.SetForegroundWindow(prev_hwnd)
    except Exception:
        pass


def _get_clipboard_text() -> str | None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
    user32.IsClipboardFormatAvailable.restype = wintypes.BOOL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.restype = wintypes.BOOL

    if not user32.IsClipboardFormatAvailable(_CF_UNICODETEXT):
        return None
    for _ in range(5):
        if user32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        return None
    try:
        handle = user32.GetClipboardData(_CF_UNICODETEXT)
        if not handle:
            return None
        ptr = kernel32.GlobalLock(handle)
        if not ptr:
            return None
        try:
            return ctypes.wstring_at(ptr)
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def _set_clipboard_text(text: str) -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.argtypes = []
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.restype = wintypes.HGLOBAL

    encoded = (text + "\0").encode("utf-16-le")
    for _ in range(5):
        if user32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        raise RuntimeError("Failed to open Windows clipboard")

    try:
        user32.EmptyClipboard()
        h_mem = kernel32.GlobalAlloc(_GMEM_MOVEABLE, len(encoded))
        if not h_mem:
            raise RuntimeError("GlobalAlloc failed for clipboard text")
        ptr = kernel32.GlobalLock(h_mem)
        if not ptr:
            kernel32.GlobalFree(h_mem)
            raise RuntimeError("GlobalLock failed for clipboard text")
        ctypes.memmove(ptr, encoded, len(encoded))
        kernel32.GlobalUnlock(h_mem)
        if not user32.SetClipboardData(_CF_UNICODETEXT, h_mem):
            kernel32.GlobalFree(h_mem)
            raise RuntimeError("SetClipboardData failed")
    finally:
        user32.CloseClipboard()


def is_chat_nav_name(name: str) -> bool:
    """Return True if a Hyperlink name is sidebar navigation chrome, not a chat."""
    norm = " ".join((name or "").strip().lower().split())
    if not norm:
        return True
    if norm in NAV_EXCLUSION_NAMES:
        return True
    if any(norm.startswith(prefix) for prefix in NAV_EXCLUSION_PREFIXES):
        return True
    return False


def filter_chat_titles(
    hyperlinks: list[dict[str, Any]], filter_text: str | None = None
) -> list[dict[str, Any]]:
    """Filter raw Hyperlink descriptors into deduplicated chat entries."""
    q = (filter_text or "").strip().lower()
    seen: set[str] = set()
    chats: list[dict[str, Any]] = []
    for item in hyperlinks:
        name = (item.get("name") or "").strip()
        if is_chat_nav_name(name):
            continue
        if q and q not in name.lower():
            continue
        dedup_key = f"{name}::{item.get('top', '')}"
        if dedup_key in seen:
            continue
        seen.add(dedup_key)
        chats.append(item)
    return chats


def match_chat_entry(
    chats: list[dict[str, Any]], query: str, exact: bool = False
) -> dict[str, Any]:
    """Match a single chat entry by exact or case-insensitive substring title."""
    target = (query or "").strip().lower()
    if not target:
        raise ValueError("Chat title query must not be empty")

    if exact:
        matches = [c for c in chats if (c.get("name") or "").strip().lower() == target]
    else:
        exact_matches = [c for c in chats if (c.get("name") or "").strip().lower() == target]
        matches = exact_matches or [c for c in chats if target in (c.get("name") or "").lower()]

    if not matches:
        raise LookupError(f"Chat '{query}' not found in Gemini Desktop sidebar")
    if len(matches) > 1:
        titles = [m.get("name") for m in matches[:5]]
        raise ValueError(
            f"Chat query '{query}' is ambiguous ({len(matches)} matches): {titles}"
        )
    return matches[0]


def _walk_controls(root: Any, max_nodes: int = 800) -> list[Any]:
    """Bounded BFS traversal over UIA descendants to avoid hangs on huge trees."""
    nodes: list[Any] = []
    queue = [root]
    while queue and len(nodes) < max_nodes:
        cur = queue.pop(0)
        try:
            children = cur.GetChildren()
        except Exception:
            continue
        for child in children:
            nodes.append(child)
            queue.append(child)
            if len(nodes) >= max_nodes:
                break
    return nodes


def _ctrl_rect_dict(ctrl: Any) -> dict[str, int]:
    try:
        r = ctrl.BoundingRectangle
        return {"left": r.left, "top": r.top, "right": r.right, "bottom": r.bottom}
    except Exception:
        return {"left": 0, "top": 0, "right": 0, "bottom": 0}


def find_main_window(pids: list[int] | None = None, timeout: float = 10.0) -> Any | None:
    import uiautomation as auto

    pid_set = set(pids) if pids else None
    deadline = time.monotonic() + timeout
    while time.monotonic() <= deadline:
        desktop = auto.GetRootControl()
        for child in desktop.GetChildren():
            try:
                if child.ClassName != "Chrome_WidgetWin_1":
                    continue
                if pid_set is not None and child.ProcessId not in pid_set:
                    continue
                if "gemini" in (child.Name or "").lower():
                    return child
            except Exception:
                continue
        if timeout <= 0:
            break
        time.sleep(0.3)
    return None


def wait_for_web_area(win: Any, timeout: float = 15.0) -> Any | None:
    """Return the main populated Google Gemini RootWebArea DocumentControl."""
    deadline = time.monotonic() + timeout
    while time.monotonic() <= deadline:
        best: Any | None = None
        best_score = -1
        for ctrl in _walk_controls(win, max_nodes=200):
            try:
                if ctrl.ControlTypeName != "DocumentControl":
                    continue
                name_l = (ctrl.Name or "").lower()
                is_root_id = ctrl.AutomationId == "RootWebArea"
                if not is_root_id and "gemini" not in name_l:
                    continue
                rect = _ctrl_rect_dict(ctrl)
                area = max(0, rect["right"] - rect["left"]) * max(0, rect["bottom"] - rect["top"])
                child_count = len(ctrl.GetChildren())
                # Skip unmounted/empty WebView shells unless we have nothing else
                if child_count == 0 and area == 0 and "gemini" not in name_l:
                    continue
                score = (1000 if "gemini" in name_l else 0) + (child_count * 10) + (1 if area > 0 else 0)
                if score > best_score:
                    best = ctrl
                    best_score = score
            except Exception:
                continue
        if best is not None:
            return best
        if timeout <= 0:
            break
        time.sleep(0.5)
    return None


def _bring_to_front(win: Any, allow_unghost: bool = True) -> None:
    hwnd = 0
    try:
        hwnd = int(win.NativeWindowHandle or 0)
    except Exception:
        hwnd = 0
    if allow_unghost and hwnd and is_ghost_mode(hwnd):
        set_ghost_mode(hwnd, False)
    if hwnd and is_ghost_mode(hwnd):
        # Keep window invisible (alpha=1) while giving brief keyboard focus for Ctrl+V
        try:
            user32 = _user32_win_api()
            user32.ShowWindow(hwnd, 4)  # SW_SHOWNOACTIVATE
            user32.SetForegroundWindow(hwnd)
        except Exception:
            pass
        time.sleep(0.18)
        return
    try:
        win.Restore()
    except Exception:
        pass
    try:
        win.SetFocus()
    except Exception:
        pass
    try:
        if hwnd:
            user32 = _user32_win_api()
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            user32.SetForegroundWindow(hwnd)
    except Exception:
        pass
    time.sleep(0.22)


def _click_control(ctrl: Any) -> str:
    """Activate a UIA control via semantic pattern first, click fallback last."""
    try:
        inv = ctrl.GetInvokePattern()
        if inv:
            inv.Invoke()
            return "invoke"
    except Exception:
        pass
    try:
        leg = ctrl.GetLegacyIAccessiblePattern()
        if leg:
            leg.DoDefaultAction()
            return "legacy_default_action"
    except Exception:
        pass
    ctrl.Click(simulateMove=False)
    return "click"


def inspect_ui_snapshot(
    pids: list[int] | None = None,
    window_timeout: float = 3.0,
    web_timeout: float = 3.0,
) -> dict[str, Any]:
    import uiautomation as auto

    with auto.UIAutomationInitializerInThread():
        win = find_main_window(pids=pids, timeout=window_timeout)
        if win is None:
            return {
                "window_found": False,
                "hwnd": None,
                "web_area_ready": False,
                "descendant_count": 0,
                "has_new_chat": False,
                "has_prompt_edit": False,
                "chat_count": 0,
            }

        nodes = _walk_controls(win, max_nodes=800)
        web = wait_for_web_area(win, timeout=web_timeout)
        web_nodes = _walk_controls(web, max_nodes=800) if web is not None else []
        all_nodes = web_nodes if web_nodes else nodes

        has_new_chat = False
        has_prompt_edit = False
        raw_links: list[dict[str, Any]] = []
        for ctrl in all_nodes:
            try:
                ct = ctrl.ControlTypeName
                nm = (ctrl.Name or "").strip()
                if ct == "EditControl":
                    has_prompt_edit = True
                elif ct == "HyperlinkControl" and nm:
                    if nm.lower() in NEW_CHAT_NAMES:
                        has_new_chat = True
                    rect = _ctrl_rect_dict(ctrl)
                    raw_links.append({"name": nm, "top": rect["top"], "left": rect["left"]})
            except Exception:
                continue

        chats = filter_chat_titles(raw_links)
        return {
            "window_found": True,
            "window_title": win.Name,
            "hwnd": win.NativeWindowHandle,
            "pid": win.ProcessId,
            "web_area_ready": web is not None,
            "descendant_count": len(all_nodes),
            "has_new_chat": has_new_chat,
            "has_prompt_edit": has_prompt_edit,
            "chat_count": len(chats),
        }


def list_chats_uia(
    pids: list[int] | None = None,
    filter_text: str | None = None,
    timeout: float = 15.0,
) -> list[dict[str, Any]]:
    import uiautomation as auto

    with auto.UIAutomationInitializerInThread():
        win = find_main_window(pids=pids, timeout=timeout)
        if win is None:
            raise RuntimeError("Gemini Desktop window not found")
        web = wait_for_web_area(win, timeout=timeout)
        if web is None:
            raise RuntimeError(
                "Gemini Desktop RootWebArea not exposed in UIA. Launch with --force-renderer-accessibility."
            )
        raw_links: list[dict[str, Any]] = []
        for ctrl in _walk_controls(web, max_nodes=800):
            try:
                if ctrl.ControlTypeName == "HyperlinkControl":
                    nm = (ctrl.Name or "").strip()
                    if nm:
                        rect = _ctrl_rect_dict(ctrl)
                        raw_links.append(
                            {
                                "name": nm,
                                "top": rect["top"],
                                "left": rect["left"],
                            }
                        )
            except Exception:
                continue
        return filter_chat_titles(raw_links, filter_text=filter_text)


def _find_new_chat_control(web: Any) -> Any | None:
    preferred: Any | None = None
    for ctrl in _walk_controls(web, max_nodes=400):
        try:
            if ctrl.ControlTypeName not in ("HyperlinkControl", "ButtonControl"):
                continue
            nm = " ".join((ctrl.Name or "").strip().lower().split())
            if nm in ("percakapan baru", "new chat"):
                return ctrl
            if nm in NEW_CHAT_NAMES and preferred is None:
                preferred = ctrl
        except Exception:
            continue
    return preferred


def _find_mode_button(web: Any, mode: str) -> Any | None:
    targets = MODE_BUTTON_NAMES.get((mode or "").strip().lower(), ())
    if not targets:
        return None
    for ctrl in _walk_controls(web, max_nodes=800):
        try:
            if ctrl.ControlTypeName not in ("ButtonControl", "RadioButtonControl", "TabItemControl"):
                continue
            nm = " ".join((ctrl.Name or "").strip().lower().split())
            if nm in targets:
                return ctrl
        except Exception:
            continue
    return None


def _is_mode_button_pressed(btn: Any) -> bool | None:
    import uiautomation as auto

    try:
        tog = btn.GetPattern(auto.PatternId.TogglePattern)
        if tog is not None:
            return bool(tog.ToggleState == 1)
    except Exception:
        pass
    try:
        aria = str(btn.GetPropertyValue(auto.PropertyId.AriaPropertiesProperty) or "").lower()
        if "pressed=true" in aria:
            return True
        if "pressed=false" in aria:
            return False
    except Exception:
        pass
    return None


def _select_mode(web: Any, mode: str, timeout: float = 8.0) -> dict[str, Any]:
    import uiautomation as auto

    norm = (mode or "").strip().lower()
    if norm not in MODE_BUTTON_NAMES:
        raise ValueError(f"Invalid mode '{mode}'. Use one of: {sorted(MODE_BUTTON_NAMES.keys())}")
    deadline = time.monotonic() + timeout
    while time.monotonic() <= deadline:
        btn = _find_mode_button(web, norm)
        if btn is not None:
            pressed = _is_mode_button_pressed(btn)
            if pressed is True:
                return {
                    "mode": norm,
                    "mode_button": btn.Name,
                    "mode_click_method": "already_selected",
                    "mode_verified": True,
                }
            method = "unknown"
            tog = None
            try:
                tog = btn.GetPattern(auto.PatternId.TogglePattern)
            except Exception:
                tog = None
            if tog is not None:
                tog.Toggle()
                method = "toggle_pattern"
            else:
                method = _click_control(btn)

            verify_deadline = time.monotonic() + 2.5
            while time.monotonic() <= verify_deadline:
                time.sleep(0.25)
                refreshed = _find_mode_button(web, norm) or btn
                if _is_mode_button_pressed(refreshed) is True:
                    return {
                        "mode": norm,
                        "mode_button": refreshed.Name,
                        "mode_click_method": method,
                        "mode_verified": True,
                    }
            raise RuntimeError(
                f"Clicked '{btn.Name}' via {method}, but ToggleState/aria pressed did not become true"
            )
        time.sleep(0.25)
    raise RuntimeError(f"Mode toggle button for '{norm}' ({MODE_BUTTON_NAMES[norm]}) not found")


def _find_prompt_edit(web: Any, timeout: float = 10.0) -> Any | None:
    deadline = time.monotonic() + timeout
    while time.monotonic() <= deadline:
        for ctrl in _walk_controls(web, max_nodes=800):
            try:
                if ctrl.ControlTypeName == "EditControl" and ctrl.IsEnabled:
                    return ctrl
            except Exception:
                continue
        time.sleep(0.3)
    return None


def _paste_and_submit(edit: Any, text: str, send: bool = True, dry_run: bool = False) -> dict[str, Any]:
    import uiautomation as auto

    prev_clip = _get_clipboard_text()
    try:
        _set_clipboard_text(text)
        edit.SetFocus()
        time.sleep(0.15)
        auto.SendKeys("{Ctrl}a{Del}", waitTime=0.05)
        auto.SendKeys("{Ctrl}v", waitTime=0.15)
        time.sleep(0.15)
        submitted = False
        if send and not dry_run:
            auto.SendKeys("{Enter}", waitTime=0.1)
            submitted = True
        return {"pasted": True, "submitted": submitted, "dry_run": dry_run, "chars": len(text)}
    finally:
        if prev_clip is not None:
            time.sleep(0.15)
            try:
                _set_clipboard_text(prev_clip)
            except Exception:
                pass


def open_new_chat_uia(
    pids: list[int] | None = None,
    prompt: str | None = None,
    mode: str | None = None,
    send: bool = True,
    dry_run: bool = False,
    timeout: float = 15.0,
) -> dict[str, Any]:
    import uiautomation as auto

    with auto.UIAutomationInitializerInThread():
        win = find_main_window(pids=pids, timeout=timeout)
        if win is None:
            raise RuntimeError("Gemini Desktop window not found")
        target_hwnd = int(win.NativeWindowHandle or 0)
        prev_hwnd = _save_foreground_hwnd()
        was_ghost = ensure_auto_ghost(target_hwnd)
        try:
            _bring_to_front(win, allow_unghost=False)
            web = wait_for_web_area(win, timeout=timeout)
            if web is None:
                raise RuntimeError(
                    "Gemini Desktop RootWebArea not exposed in UIA. Launch with --force-renderer-accessibility."
                )
            new_btn = _find_new_chat_control(web)
            if new_btn is None:
                raise RuntimeError("Could not find 'Percakapan baru' / 'New chat' control")
            method = _click_control(new_btn)
            time.sleep(0.6)

            result: dict[str, Any] = {
                "action": "new_chat",
                "clicked_control": new_btn.Name,
                "click_method": method,
                "prompt_provided": bool(prompt),
                "ghost_mode": was_ghost,
            }
            web = wait_for_web_area(win, timeout=timeout) or web
            if mode:
                result.update(_select_mode(web, mode, timeout=min(timeout, 8.0)))
                web = wait_for_web_area(win, timeout=timeout) or web
            if prompt:
                edit = _find_prompt_edit(web, timeout=10.0)
                if edit is None:
                    raise RuntimeError("Prompt Edit box not found after opening new chat")
                result.update(_paste_and_submit(edit, prompt, send=send, dry_run=dry_run))
            return result
        finally:
            if not dry_run or was_ghost:
                _restore_foreground_hwnd(prev_hwnd, target_hwnd, was_ghost)


def switch_chat_uia(
    title: str,
    pids: list[int] | None = None,
    exact: bool = False,
    timeout: float = 15.0,
) -> dict[str, Any]:
    import uiautomation as auto

    with auto.UIAutomationInitializerInThread():
        win = find_main_window(pids=pids, timeout=timeout)
        if win is None:
            raise RuntimeError("Gemini Desktop window not found")
        target_hwnd = int(win.NativeWindowHandle or 0)
        prev_hwnd = _save_foreground_hwnd()
        was_ghost = ensure_auto_ghost(target_hwnd)
        try:
            _bring_to_front(win, allow_unghost=False)
            web = wait_for_web_area(win, timeout=timeout)
            if web is None:
                raise RuntimeError(
                    "Gemini Desktop RootWebArea not exposed in UIA. Launch with --force-renderer-accessibility."
                )
            ctrl_map: list[tuple[dict[str, Any], Any]] = []
            for ctrl in _walk_controls(web, max_nodes=800):
                try:
                    if ctrl.ControlTypeName == "HyperlinkControl":
                        nm = (ctrl.Name or "").strip()
                        if nm and not is_chat_nav_name(nm):
                            rect = _ctrl_rect_dict(ctrl)
                            ctrl_map.append(({"name": nm, "top": rect["top"], "left": rect["left"]}, ctrl))
                except Exception:
                    continue

            candidates = filter_chat_titles([c[0] for c in ctrl_map])
            chosen = match_chat_entry(candidates, title, exact=exact)
            target_ctrl = next(
                ctrl
                for desc, ctrl in ctrl_map
                if desc["name"] == chosen["name"] and desc["top"] == chosen["top"]
            )
            method = _click_control(target_ctrl)
            time.sleep(0.4)
            return {
                "action": "switch_chat",
                "title": chosen["name"],
                "click_method": method,
                "ghost_mode": was_ghost,
            }
        finally:
            if was_ghost:
                _restore_foreground_hwnd(prev_hwnd, target_hwnd, was_ghost)


def send_prompt_uia(
    text: str,
    chat_title: str | None = None,
    pids: list[int] | None = None,
    dry_run: bool = False,
    timeout: float = 15.0,
) -> dict[str, Any]:
    import uiautomation as auto

    if chat_title:
        switch_chat_uia(chat_title, pids=pids, timeout=timeout)
        time.sleep(0.4)

    with auto.UIAutomationInitializerInThread():
        win = find_main_window(pids=pids, timeout=timeout)
        if win is None:
            raise RuntimeError("Gemini Desktop window not found")
        target_hwnd = int(win.NativeWindowHandle or 0)
        prev_hwnd = _save_foreground_hwnd()
        was_ghost = ensure_auto_ghost(target_hwnd)
        try:
            _bring_to_front(win, allow_unghost=False)
            web = wait_for_web_area(win, timeout=timeout)
            if web is None:
                raise RuntimeError(
                    "Gemini Desktop RootWebArea not exposed in UIA. Launch with --force-renderer-accessibility."
                )
            edit = _find_prompt_edit(web, timeout=10.0)
            if edit is None:
                raise RuntimeError("Prompt Edit box not found in Gemini Desktop")
            res = _paste_and_submit(edit, text, send=True, dry_run=dry_run)
            res["action"] = "send_prompt"
            res["ghost_mode"] = was_ghost
            if chat_title:
                res["chat_title"] = chat_title
            return res
        finally:
            if not dry_run or was_ghost:
                _restore_foreground_hwnd(prev_hwnd, target_hwnd, was_ghost)


def read_visible_text_uia(
    pids: list[int] | None = None,
    max_chars: int = 4000,
    timeout: float = 15.0,
) -> dict[str, Any]:
    import uiautomation as auto

    with auto.UIAutomationInitializerInThread():
        win = find_main_window(pids=pids, timeout=timeout)
        if win is None:
            raise RuntimeError("Gemini Desktop window not found")
        web = wait_for_web_area(win, timeout=timeout)
        if web is None:
            raise RuntimeError(
                "Gemini Desktop RootWebArea not exposed in UIA. Launch with --force-renderer-accessibility."
            )
        chunks: list[str] = []
        seen: set[str] = set()
        for ctrl in _walk_controls(web, max_nodes=800):
            try:
                if ctrl.ControlTypeName in ("TextControl", "GroupControl"):
                    nm = (ctrl.Name or "").strip()
                    if not nm or nm in seen or is_chat_nav_name(nm):
                        continue
                    seen.add(nm)
                    chunks.append(nm)
            except Exception:
                continue
        combined = "\n".join(chunks)
        truncated = len(combined) > max_chars
        return {
            "text": combined[-max_chars:] if truncated else combined,
            "total_chars": len(combined),
            "truncated": truncated,
            "chunk_count": len(chunks),
        }
