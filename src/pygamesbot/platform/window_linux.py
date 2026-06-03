"""linux window management via xdotool."""

from __future__ import annotations

import subprocess
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from PIL.Image import Image


def _run(cmd: list) -> str:
    try:
        return subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True).strip()
    except subprocess.CalledProcessError:
        return ""


def find_game_window(title: str | None = None, process_name: str | None = None) -> Any | None:
    """find a game window by title and/or process name; returns window id or None."""
    if title is not None:
        result = _run(["xdotool", "search", "--name", title])
        if result:
            wids = result.strip().split("\n")
            if process_name is None:
                return wids[-1]
            for wid in wids:
                pid = _run(["xdotool", "getwindowpid", wid])
                if pid:
                    proc = _run(["cat", f"/proc/{pid}/comm"])
                    if process_name.lower() in proc.lower():
                        return wid
    elif process_name is not None:
        result = _run(["xdotool", "search", "--classname", process_name])
        if result:
            return result.strip().split("\n")[-1]
    return None


def is_window_focused(hwnd: Any | None = None, title: str | None = None, process_name: str | None = None) -> bool:
    active = _run(["xdotool", "getactivewindow"])
    if hwnd is not None:
        return active == str(hwnd)
    if title is not None:
        active_title = _run(["xdotool", "getwindowname", active])
        if title.lower() not in active_title.lower():
            return False
    if process_name is not None:
        pid = _run(["xdotool", "getwindowpid", active])
        if pid:
            proc = _run(["cat", f"/proc/{pid}/comm"])
            return process_name.lower() in proc.lower()
        return False
    return bool(active)


def focus_window(hwnd: Any, maximize: bool = False) -> None:
    """raise and focus a window, un-minimizing if needed."""
    _run(["xdotool", "windowactivate", "--sync", str(hwnd)])
    if maximize:
        _run(["xdotool", "windowmaximize", str(hwnd)])


def force_focus_window(hwnd: Any, take_away_focus: bool = True) -> Any:
    """actively focus the window, optionally returning focus to the desktop."""
    focus_window(hwnd)
    if take_away_focus:
        time.sleep(0.05)
        _run(["xdotool", "key", "super"])
    return hwnd


def restore_window_focus(hwnd: Any | None) -> None:
    if hwnd:
        _run(["xdotool", "windowfocus", "--sync", str(hwnd)])


def get_current_focused_window() -> Any:
    return _run(["xdotool", "getactivewindow"])


def wait_for_window_focus(title: str | None = None, process_name: str | None = None,
                          take_away_focus: bool = True) -> Any:
    """block until the target window gains focus; returns window id."""
    while True:
        if is_window_focused(title=title, process_name=process_name):
            hwnd = get_current_focused_window()
            if take_away_focus:
                _run(["xdotool", "key", "super"])
            return hwnd
        time.sleep(0.1)


def get_client_origin(hwnd: Any) -> tuple[int, int]:
    """return screen coordinates of the client area origin (same as window origin on linux)."""
    rect = get_window_rect(hwnd)
    return (rect[0], rect[1]) if rect else (0, 0)


def get_window_rect(hwnd: Any) -> tuple[int, int, int, int] | None:
    """return (x, y, width, height) of the window, or None."""
    geom = _run(["xdotool", "getwindowgeometry", "--shell", str(hwnd)])
    if not geom:
        return None
    data = {}
    for line in geom.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip()
    try:
        return (int(data["X"]), int(data["Y"]), int(data["WIDTH"]), int(data["HEIGHT"]))
    except (KeyError, ValueError):
        return None


def set_window_geometry(hwnd: Any, x: int, y: int, width: int, height: int) -> None:
    """move and resize a window."""
    _run(["xdotool", "windowsize", str(hwnd), str(width), str(height)])
    _run(["xdotool", "windowmove", str(hwnd), str(x), str(y)])


def capture_window(hwnd: Any) -> Image:
    """capture window contents as a PIL Image."""
    rect = get_window_rect(hwnd)
    if rect is None:
        import pyautogui
        return pyautogui.screenshot()

    x, y, w, h = rect
    try:
        import pyautogui
        return pyautogui.screenshot(region=(x, y, w, h))
    except Exception:
        import pyautogui
        return pyautogui.screenshot()
