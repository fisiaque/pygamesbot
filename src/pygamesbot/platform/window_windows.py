"""windows window management via win32gui/psutil."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import psutil
import pydirectinput
import win32con
import win32gui
import win32process

if TYPE_CHECKING:
    from PIL.Image import Image


def _get_all_windows() -> list:
    """return list of (hwnd, title, pid) for all visible windows."""
    results = []

    def callback(hwnd: int, _: object) -> None:
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                results.append((hwnd, title, pid))

    win32gui.EnumWindows(callback, None)
    return results


def find_game_window(title: str | None = None, process_name: str | None = None) -> Any | None:
    """find a game window by title and/or process name; returns hwnd or None."""
    for hwnd, win_title, pid in _get_all_windows():
        title_match = title is None or title.lower() in win_title.lower()
        if title_match and process_name is not None:
            try:
                proc = psutil.Process(pid)
                if process_name.lower() not in proc.name().lower():
                    continue
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        elif not title_match:
            continue
        return hwnd
    return None


def is_window_focused(hwnd: Any | None = None, title: str | None = None, process_name: str | None = None) -> bool:
    fg = win32gui.GetForegroundWindow()
    if hwnd is not None:
        return fg == hwnd
    fg_title = win32gui.GetWindowText(fg)
    title_ok = title is None or (title.lower() in fg_title.lower())
    if not title_ok:
        return False
    if process_name is not None:
        try:
            _, pid = win32process.GetWindowThreadProcessId(fg)
            proc = psutil.Process(pid)
            return process_name.lower() in proc.name().lower()
        except Exception:
            return False
    return True


def focus_window(hwnd: Any, maximize: bool = False) -> None:
    """bring a window to the foreground, restoring from minimized if needed."""
    import time
    placement = win32gui.GetWindowPlacement(hwnd)
    if placement[1] == win32con.SW_SHOWMINIMIZED:
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        time.sleep(0.05)

    if maximize:
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)

    # fake alt press to satisfy windows' foreground-lock policy
    pydirectinput.press("altleft")
    win32gui.SetForegroundWindow(hwnd)

    deadline = time.time() + 2.0
    while time.time() < deadline:
        if win32gui.GetForegroundWindow() == hwnd:
            return
        time.sleep(0.05)


def force_focus_window(hwnd: Any, take_away_focus: bool = True) -> Any:
    """actively focus the window, optionally returning focus to the desktop."""
    import time
    focus_window(hwnd)
    if take_away_focus:
        time.sleep(0.05)
        pydirectinput.press("altleft")
        win32gui.SetForegroundWindow(win32gui.GetDesktopWindow())
    return hwnd


def restore_window_focus(hwnd: Any | None) -> None:
    if hwnd and hwnd != 0:
        pydirectinput.press("altleft")
        win32gui.SetForegroundWindow(hwnd)
        while win32gui.GetForegroundWindow() == 0:
            pass


def get_current_focused_window() -> Any:
    return win32gui.GetForegroundWindow()


def wait_for_window_focus(title: str | None = None, process_name: str | None = None,
                          take_away_focus: bool = True) -> Any:
    """block until the target window gains focus; returns hwnd."""
    import time
    while True:
        if is_window_focused(title=title, process_name=process_name):
            hwnd = win32gui.GetForegroundWindow()
            if take_away_focus:
                pydirectinput.press("altleft")
                win32gui.SetForegroundWindow(win32gui.GetDesktopWindow())
            return hwnd
        time.sleep(0.1)


def get_client_origin(hwnd: Any) -> tuple[int, int]:
    """return screen coordinates of the client area's top-left corner via ClientToScreen."""
    try:
        return win32gui.ClientToScreen(hwnd, (0, 0))
    except Exception:
        rect = get_window_rect(hwnd)
        return (rect[0], rect[1]) if rect else (0, 0)


def get_window_rect(hwnd: Any) -> tuple[int, int, int, int] | None:
    """return (x, y, width, height) of the window, or None."""
    try:
        rect = win32gui.GetWindowRect(hwnd)
        x, y, x2, y2 = rect
        return (x, y, x2 - x, y2 - y)
    except Exception:
        return None


def set_window_geometry(hwnd: Any, x: int, y: int, width: int, height: int) -> None:
    """move and resize a window; restores from maximized/minimized first."""
    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    win32gui.MoveWindow(hwnd, x, y, width, height, True)


def capture_window(hwnd: Any) -> Image:
    """capture window contents as a PIL Image using PrintWindow."""
    import ctypes

    import win32ui
    from PIL import Image

    rect = win32gui.GetWindowRect(hwnd)
    x, y, x2, y2 = rect
    w = x2 - x
    h = y2 - y

    hwnd_dc = win32gui.GetWindowDC(hwnd)
    mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
    save_dc = mfc_dc.CreateCompatibleDC()
    save_bitmap = win32ui.CreateBitmap()
    try:
        save_bitmap.CreateCompatibleBitmap(mfc_dc, w, h)
        save_dc.SelectObject(save_bitmap)

        # pw_renderfullcontent = 2 captures hidden/off-screen areas
        ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 2)  # type: ignore[attr-defined]

        bmp_info = save_bitmap.GetInfo()
        bmp_str = save_bitmap.GetBitmapBits(True)
        img = Image.frombuffer(
            "RGB",
            (bmp_info["bmWidth"], bmp_info["bmHeight"]),
            bmp_str, "raw", "BGRX", 0, 1,
        )
    finally:
        win32gui.DeleteObject(save_bitmap.GetHandle())
        save_dc.DeleteDC()
        mfc_dc.DeleteDC()
        win32gui.ReleaseDC(hwnd, hwnd_dc)

    return img
