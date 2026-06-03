"""windows keyboard/mouse input backend — pydirectinput for keyboard, ctypes mouse_event for mouse."""

import ctypes
import ctypes.wintypes
import sys
import time
from typing import Any

import pydirectinput

_user32: Any
if sys.platform == "win32":
    _user32 = ctypes.windll.user32  # type: ignore[attr-defined]
else:
    _user32 = None

# mouse_event flags
MOUSEEVENTF_MOVE        = 0x0001
MOUSEEVENTF_LEFTDOWN    = 0x0002
MOUSEEVENTF_LEFTUP      = 0x0004
MOUSEEVENTF_RIGHTDOWN   = 0x0008
MOUSEEVENTF_RIGHTUP     = 0x0010
MOUSEEVENTF_MIDDLEDOWN  = 0x0020
MOUSEEVENTF_MIDDLEUP    = 0x0040
MOUSEEVENTF_ABSOLUTE    = 0x8000
MOUSEEVENTF_VIRTUALDESK = 0x4000

_MOVE_ABS = MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE | MOUSEEVENTF_VIRTUALDESK

# GetSystemMetrics indices for the virtual desktop
_SM_XVIRTUALSCREEN  = 76
_SM_YVIRTUALSCREEN  = 77
_SM_CXVIRTUALSCREEN = 78
_SM_CYVIRTUALSCREEN = 79

_CLICK_FLAGS: dict[str, tuple[int, int]] = {
    "left":   (MOUSEEVENTF_LEFTDOWN,   MOUSEEVENTF_LEFTUP),
    "right":  (MOUSEEVENTF_RIGHTDOWN,  MOUSEEVENTF_RIGHTUP),
    "middle": (MOUSEEVENTF_MIDDLEDOWN, MOUSEEVENTF_MIDDLEUP),
}


def _get_dpi_scale() -> float:
    """return the system dpi scale factor (1.0 = 96 dpi)."""
    try:
        return _user32.GetDpiForSystem() / 96.0
    except Exception:
        return 1.0


def _logical_to_absolute(lx: int, ly: int) -> tuple[int, int]:
    """convert logical screen coordinates to normalised [0-65535] absolute coords."""
    scale = _get_dpi_scale()

    vx = round(_user32.GetSystemMetrics(_SM_XVIRTUALSCREEN)  * scale)
    vy = round(_user32.GetSystemMetrics(_SM_YVIRTUALSCREEN)  * scale)
    vw = round(_user32.GetSystemMetrics(_SM_CXVIRTUALSCREEN) * scale)
    vh = round(_user32.GetSystemMetrics(_SM_CYVIRTUALSCREEN) * scale)

    px = round(lx * scale)
    py = round(ly * scale)

    nx = int((px - vx + 0.5) * 65536 / vw)
    ny = int((py - vy + 0.5) * 65536 / vh)
    return max(0, min(65535, nx)), max(0, min(65535, ny))


def _raw_mouse_event(flags: int, dx: int = 0, dy: int = 0) -> None:
    _user32.mouse_event(flags, dx, dy, 0, 0)


def _get_cursor_pos() -> tuple[int, int]:
    """return current cursor position in logical screen coordinates."""
    pt = ctypes.wintypes.POINT()
    _user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


def _di_reconcile_nudge() -> None:
    """fire +1/-1 relative nudge to reconcile DirectInput raw-input state."""
    _raw_mouse_event(MOUSEEVENTF_MOVE, 1, 0)
    _raw_mouse_event(MOUSEEVENTF_MOVE, -1, 0)


def _do_click(
    button: str = "left",
    clicks: int = 1,
    hold: float = 0.033,
    interval: float = 0.05,
) -> None:
    """fire clicks button-down/up pairs."""
    down_flag, up_flag = _CLICK_FLAGS[button]
    for i in range(clicks):
        _raw_mouse_event(down_flag)
        time.sleep(hold)
        _raw_mouse_event(up_flag)
        if i < clicks - 1:
            time.sleep(interval)


def press_key(key: str) -> None:
    pydirectinput.press(key)


def key_down(key: str) -> None:
    pydirectinput.keyDown(key)


def key_up(key: str) -> None:
    pydirectinput.keyUp(key)


def mouse_left_click() -> None:
    """left-click at the current cursor position."""
    _do_click("left")


def mouse_right_click() -> None:
    """right-click at the current cursor position."""
    _do_click("right")


def mouse_move(x: int, y: int, duration: float = 0) -> None:
    """move cursor to logical screen position (x, y) using MOUSEEVENTF_ABSOLUTE."""
    if duration <= 0:
        nx, ny = _logical_to_absolute(x, y)
        _raw_mouse_event(_MOVE_ABS, nx, ny)
        _di_reconcile_nudge()
        return

    cx, cy = _get_cursor_pos()
    steps = max(2, round(duration * 60))
    delay = duration / steps

    for i in range(1, steps + 1):
        ix = round(cx + (x - cx) * i / steps)
        iy = round(cy + (y - cy) * i / steps)
        nx, ny = _logical_to_absolute(ix, iy)
        _raw_mouse_event(_MOVE_ABS, nx, ny)
        time.sleep(delay)

    # single nudge at end — not per-step to avoid jitter
    _di_reconcile_nudge()


def mouse_click_at(
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1,
    duration: float = 0,
    click_hold_duration: float = 0.033,
    click_interval: float = 0.05,
) -> None:
    """move to (x, y) then click using absolute positioning."""
    mouse_move(x, y, duration)
    _do_click(button, clicks, click_hold_duration, click_interval)


def mouse_scroll(clicks: int) -> None:
    import win32api
    import win32con
    win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, clicks * 120, 0)


def mouse_drag(
    x: int,
    y: int,
    pixel_x: int,
    pixel_y: int,
    button: str = "left",
    duration: float = 0.1,
) -> None:
    """drag from (x, y) by (pixel_x, pixel_y) pixels using MOUSEEVENTF_ABSOLUTE."""
    down_flag, up_flag = _CLICK_FLAGS[button]
    tx, ty = x + pixel_x, y + pixel_y

    mouse_move(x, y)
    _raw_mouse_event(down_flag)
    time.sleep(0.033)

    mouse_move(tx, ty, duration)

    time.sleep(0.033)
    _raw_mouse_event(up_flag)


__all__ = [
    "press_key", "key_down", "key_up",
    "mouse_left_click", "mouse_right_click", "mouse_move",
    "mouse_click_at", "mouse_scroll", "mouse_drag",
]
