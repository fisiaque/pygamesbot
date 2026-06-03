"""macos window management via applescript."""

from __future__ import annotations

import subprocess
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from PIL.Image import Image


def _run_applescript(script: str) -> str:
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return result.stdout.strip()


def _get_frontmost_info() -> dict:
    script = r"""
    tell application "System Events"
        set frontProc to first application process whose frontmost is true
        set appName to name of frontProc
        set winTitle to ""
        try
            set winTitle to name of front window of frontProc
        end try
        return appName & "||" & winTitle
    end tell
    """
    out = _run_applescript(script)
    parts = (out.split("||", 1) + [""])[:2]
    return {"process": parts[0], "title": parts[1]}


def _list_running_processes() -> list:
    """return list of running application process names via applescript."""
    script = """
    tell application "System Events"
        return name of every application process
    end tell
    """
    out = _run_applescript(script)
    return [p.strip() for p in out.split(",")]


def find_game_window(title: str | None = None, process_name: str | None = None) -> Any | None:
    """find a game window by title and/or process name; returns process name or None."""
    procs = _list_running_processes()
    for proc in procs:
        proc_match = process_name is None or process_name.lower() in proc.lower()
        if not proc_match:
            continue
        if title is not None:
            check_script = f"""
            tell application "System Events"
                set p to first application process whose name is "{proc}"
                try
                    return name of front window of p
                on error
                    return ""
                end try
            end tell
            """
            win_title = _run_applescript(check_script)
            if title.lower() not in win_title.lower():
                continue
        return proc
    return None


def is_window_focused(hwnd: Any | None = None, title: str | None = None, process_name: str | None = None) -> bool:
    info = _get_frontmost_info()
    if hwnd is not None:
        return info["process"] == hwnd
    proc_ok = process_name is None or process_name.lower() in info["process"].lower()
    title_ok = title is None or title.lower() in info["title"].lower()
    return proc_ok and title_ok


def focus_window(hwnd: Any, maximize: bool = False) -> None:
    """focus a window by process name; requires accessibility permissions."""
    script = f"""
    tell application "{hwnd}"
        activate
    end tell
    tell application "System Events"
        set frontmost of first application process whose name is "{hwnd}" to true
    end tell
    """
    subprocess.run(["osascript", "-e", script], check=True)
    waited: float = 0.0
    while waited < 5.0:
        if is_window_focused(hwnd=hwnd):
            return
        time.sleep(0.1)
        waited += 0.1


def _return_focus_to_desktop() -> None:
    """return focus to finder (the macos desktop proxy)."""
    try:
        subprocess.run(
            ["osascript", "-e",
             'tell application "System Events" to set frontmost of '
             'first application process whose name is "Finder" to true'],
            capture_output=True,
        )
    except Exception:
        pass


def force_focus_window(hwnd: Any, take_away_focus: bool = True) -> Any:
    """actively focus the window, optionally returning focus to the desktop."""
    focus_window(hwnd)
    if take_away_focus:
        time.sleep(0.05)
        _return_focus_to_desktop()
    return hwnd


def restore_window_focus(hwnd: Any | None) -> None:
    if hwnd:
        try:
            focus_window(hwnd)
        except Exception:
            pass


def get_current_focused_window() -> Any:
    return _get_frontmost_info()["process"]


def wait_for_window_focus(title: str | None = None, process_name: str | None = None,
                          take_away_focus: bool = True) -> Any:
    """block until the target window gains focus; returns process name as handle."""
    while True:
        if is_window_focused(title=title, process_name=process_name):
            handle = get_current_focused_window()
            if take_away_focus:
                _return_focus_to_desktop()
            return handle
        time.sleep(0.1)


def get_client_origin(hwnd: Any) -> tuple[int, int]:
    """return screen coordinates of the client area origin (same as window origin on macos)."""
    rect = get_window_rect(hwnd)
    return (rect[0], rect[1]) if rect else (0, 0)


def get_window_rect(hwnd: Any) -> tuple[int, int, int, int] | None:
    """return (x, y, width, height) of the window, or None."""
    script = f"""
    tell application "System Events"
        set p to first application process whose name is "{hwnd}"
        set w to front window of p
        set pos to position of w
        set sz to size of w
        return (item 1 of pos as string) & "," & (item 2 of pos as string) & "," & (item 1 of sz as string) & "," & (item 2 of sz as string)
    end tell
    """
    out = _run_applescript(script)
    if not out:
        return None
    try:
        parts = [int(v.strip()) for v in out.split(",")]
        return (parts[0], parts[1], parts[2], parts[3])
    except Exception:
        return None


def set_window_geometry(hwnd: Any, x: int, y: int, width: int, height: int) -> None:
    """move and resize a window."""
    script = f"""
    tell application "System Events"
        set p to first application process whose name is "{hwnd}"
        set w to front window of p
        set position of w to {{{x}, {y}}}
        set size of w to {{{width}, {height}}}
    end tell
    """
    _run_applescript(script)


def capture_window(hwnd: Any) -> Image:
    """capture window contents as a PIL Image using screencapture."""
    import os
    import tempfile

    from PIL import Image

    rect = get_window_rect(hwnd)
    if rect is None:
        import pyautogui
        return pyautogui.screenshot()

    x, y, w, h = rect
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        tmp_path = f.name

    try:
        subprocess.run(
            ["screencapture", "-x", "-R", f"{x},{y},{w},{h}", tmp_path],
            check=True
        )
        return Image.open(tmp_path).copy()
    finally:
        os.unlink(tmp_path)
