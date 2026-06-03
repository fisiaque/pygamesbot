"""linux keyboard/mouse input backend — pynput for keyboard, /dev/uinput for mouse."""

from __future__ import annotations

import atexit
import ctypes
import ctypes.util
import struct
import sys
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pynput.keyboard import Controller as KeyboardController
    from pynput.keyboard import Key
    from pynput.mouse import Button
    from pynput.mouse import Controller as MouseController

if sys.platform == "linux":
    from fcntl import ioctl as _ioctl
else:
    def _ioctl(*_args: object, **_kwargs: object) -> None:  # type: ignore[misc]
        raise NotImplementedError("fcntl.ioctl is Linux-only")

# linux input-event-codes
EV_SYN     = 0x00
EV_KEY     = 0x01
EV_ABS     = 0x03
EV_REL     = 0x02
SYN_REPORT = 0
ABS_X      = 0x00
ABS_Y      = 0x01
REL_X      = 0x00
REL_Y      = 0x01
REL_WHEEL  = 0x08
BTN_LEFT   = 0x110
BTN_RIGHT  = 0x111
BTN_MIDDLE = 0x112

# uinput ioctl codes
UI_SET_EVBIT   = 0x40045564
UI_SET_ABSBIT  = 0x40045567
UI_SET_RELBIT  = 0x40045566
UI_SET_KEYBIT  = 0x40045568
UI_DEV_CREATE  = 0x5501
UI_DEV_DESTROY = 0x5502
UI_DEV_SETUP   = 0x405c5503
UI_ABS_SETUP   = 0x401c5504

_EV_FMT  = "llHHi"
_EV_SIZE = struct.calcsize(_EV_FMT)

_BUTTON_MAP: dict[str, int] = {
    "left":   BTN_LEFT,
    "right":  BTN_RIGHT,
    "middle": BTN_MIDDLE,
}


class _UInputMouse:
    """thin wrapper around /dev/uinput for absolute mouse + button events."""

    def __init__(self, screen_w: int, screen_h: int) -> None:
        self._fd = open("/dev/uinput", "wb", buffering=0)
        fd = self._fd.fileno()

        for ev in (EV_KEY, EV_ABS, EV_REL, EV_SYN):
            _ioctl(fd, UI_SET_EVBIT, ev)

        for axis in (ABS_X, ABS_Y):
            _ioctl(fd, UI_SET_ABSBIT, axis)

        for axis in (REL_X, REL_Y, REL_WHEEL):
            _ioctl(fd, UI_SET_RELBIT, axis)

        for btn in (BTN_LEFT, BTN_RIGHT, BTN_MIDDLE):
            _ioctl(fd, UI_SET_KEYBIT, btn)

        for axis, max_val in ((ABS_X, screen_w - 1), (ABS_Y, screen_h - 1)):
            setup = struct.pack("H2x6i", axis, 0, 0, max_val, 0, 0, 0)
            _ioctl(fd, UI_ABS_SETUP, setup)

        name  = b"pygamesbot-mouse\x00" + b"\x00" * 63
        setup = struct.pack("HHHH80sI", 3, 0, 0, 1, name, 0)
        _ioctl(fd, UI_DEV_SETUP, setup)
        _ioctl(fd, UI_DEV_CREATE)

    def _write(self, ev_type: int, code: int, value: int) -> None:
        self._fd.write(struct.pack(_EV_FMT, 0, 0, ev_type, code, value))

    def _sync(self) -> None:
        self._write(EV_SYN, SYN_REPORT, 0)

    def move_absolute(self, x: int, y: int) -> None:
        self._write(EV_ABS, ABS_X, x)
        self._write(EV_ABS, ABS_Y, y)
        self._sync()

    def rel_nudge(self) -> None:
        """send +1/-1 ev_rel nudge to reconcile raw-input game state."""
        self._write(EV_REL, REL_X, 1)
        self._sync()
        self._write(EV_REL, REL_X, -1)
        self._sync()

    def click(
        self,
        button: str = "left",
        clicks: int = 1,
        hold: float = 0.033,
        interval: float = 0.05,
    ) -> None:
        btn = _BUTTON_MAP[button]
        for i in range(clicks):
            self._write(EV_KEY, btn, 1)
            self._sync()
            time.sleep(hold)
            self._write(EV_KEY, btn, 0)
            self._sync()
            if i < clicks - 1:
                time.sleep(interval)

    def press_button(self, button: str = "left") -> None:
        """hold a mouse button down without releasing."""
        self._write(EV_KEY, _BUTTON_MAP[button], 1)
        self._sync()

    def release_button(self, button: str = "left") -> None:
        """release a previously held mouse button."""
        self._write(EV_KEY, _BUTTON_MAP[button], 0)
        self._sync()

    def scroll(self, clicks: int) -> None:
        self._write(EV_REL, REL_WHEEL, clicks)
        self._sync()

    def close(self) -> None:
        """destroy the kernel virtual device and close the file descriptor."""
        try:
            _ioctl(self._fd.fileno(), UI_DEV_DESTROY)
        except Exception:
            pass
        try:
            self._fd.close()
        except Exception:
            pass


# x11 cursor position helpers
_x11_lib: ctypes.CDLL | None = None
_x11_dpy: int | None         = None
_tracked_x: int = 0
_tracked_y: int = 0


def _init_x11() -> None:
    global _x11_lib, _x11_dpy
    if _x11_lib is not None:
        return
    try:
        name = ctypes.util.find_library("X11") or "libX11.so.6"
        lib  = ctypes.CDLL(name)
        dpy  = lib.XOpenDisplay(None)
        if dpy:
            _x11_lib = lib
            _x11_dpy = dpy
    except Exception:
        pass


def _get_screen_size() -> tuple[int, int]:
    """best-effort screen resolution for the ev_abs axis range."""
    _init_x11()
    if _x11_lib and _x11_dpy:
        try:
            w = _x11_lib.XDisplayWidth(_x11_dpy, 0)
            h = _x11_lib.XDisplayHeight(_x11_dpy, 0)
            if w > 0 and h > 0:
                return w, h
        except Exception:
            pass
    try:
        import pathlib
        for p in pathlib.Path("/sys/class/drm").glob("*/modes"):
            line = p.read_text().splitlines()[0]
            w, h = map(int, line.split("x"))
            return w, h
    except Exception:
        pass
    return 7680, 4320  # 8k ceiling — safe fallback


_uinput: _UInputMouse | None
try:
    _screen_w, _screen_h = _get_screen_size()
    _uinput = _UInputMouse(_screen_w, _screen_h)
    _uinput_available = True
except (PermissionError, FileNotFoundError, OSError):
    _uinput = None
    _uinput_available = False


def _cleanup_uinput() -> None:
    """destroy the uinput kernel device on exit."""
    if _uinput is not None:
        _uinput.close()


atexit.register(_cleanup_uinput)


def _get_cursor_pos() -> tuple[int, int]:
    global _tracked_x, _tracked_y
    _init_x11()
    if _x11_lib and _x11_dpy:
        try:
            root         = _x11_lib.XDefaultRootWindow(_x11_dpy)
            root_return  = ctypes.c_ulong()
            child_return = ctypes.c_ulong()
            root_x       = ctypes.c_int()
            root_y       = ctypes.c_int()
            win_x        = ctypes.c_int()
            win_y        = ctypes.c_int()
            mask         = ctypes.c_uint()
            _x11_lib.XQueryPointer(
                _x11_dpy, root,
                ctypes.byref(root_return), ctypes.byref(child_return),
                ctypes.byref(root_x), ctypes.byref(root_y),
                ctypes.byref(win_x),  ctypes.byref(win_y),
                ctypes.byref(mask),
            )
            _tracked_x, _tracked_y = root_x.value, root_y.value
        except Exception:
            pass
    return _tracked_x, _tracked_y


# keyboard — fully deferred pynput import (pynput calls XOpenDisplay at import time)
_keyboard: KeyboardController | None = None
_SPECIAL_KEYS: dict[str, Key] | None = None


def _ensure_keyboard() -> None:
    """import pynput and initialise the controller lazily on first use."""
    global _keyboard, _SPECIAL_KEYS
    if _keyboard is not None:
        return
    from pynput.keyboard import Controller, Key  # noqa: PLC0415
    _SPECIAL_KEYS = {
        "enter": Key.enter, "return": Key.enter,
        "esc": Key.esc, "escape": Key.esc,
        "space": Key.space, "tab": Key.tab,
        "backspace": Key.backspace, "delete": Key.delete, "del": Key.delete,
        "shift": Key.shift, "shiftleft": Key.shift_l, "shiftright": Key.shift_r,
        "ctrl": Key.ctrl, "ctrlleft": Key.ctrl_l, "ctrlright": Key.ctrl_r,
        "alt": Key.alt, "altleft": Key.alt_l, "altright": Key.alt_r,
        "up": Key.up, "down": Key.down, "left": Key.left, "right": Key.right,
        "home": Key.home, "end": Key.end,
        "pageup": Key.page_up, "pgup": Key.page_up,
        "pagedown": Key.page_down, "pgdn": Key.page_down,
        "f1": Key.f1, "f2": Key.f2, "f3": Key.f3, "f4": Key.f4,
        "f5": Key.f5, "f6": Key.f6, "f7": Key.f7, "f8": Key.f8,
        "f9": Key.f9, "f10": Key.f10, "f11": Key.f11, "f12": Key.f12,
        "capslock": Key.caps_lock,
        "win": Key.cmd, "command": Key.cmd,
        "option": Key.alt, "optionleft": Key.alt_l, "optionright": Key.alt_r,
        "shiftlock": Key.shift_l,
    }
    _keyboard = Controller()


def _get_keyboard() -> KeyboardController:
    _ensure_keyboard()
    assert _keyboard is not None
    return _keyboard


def _k(key: str) -> Key | str:
    _ensure_keyboard()
    assert _SPECIAL_KEYS is not None
    return _SPECIAL_KEYS.get(key.lower(), key)


def press_key(key: str) -> None:
    k = _k(key)
    kb = _get_keyboard()
    kb.press(k)
    kb.release(k)


def key_down(key: str) -> None:
    _get_keyboard().press(_k(key))


def key_up(key: str) -> None:
    _get_keyboard().release(_k(key))


# mouse pynput fallback — also fully deferred
_pynput_mouse: MouseController | None = None


def _get_pynput_mouse() -> MouseController:
    global _pynput_mouse
    if _pynput_mouse is None:
        from pynput.mouse import Controller  # noqa: PLC0415
        _pynput_mouse = Controller()
    return _pynput_mouse


def _pynput_mouse_move(x: int, y: int, duration: float = 0) -> None:
    m = _get_pynput_mouse()
    if duration <= 0:
        m.position = (x, y)
        return
    cx, cy = m.position
    steps = max(2, round(duration * 60))
    delay = duration / steps
    for i in range(1, steps + 1):
        nx = round(cx + (x - cx) * i / steps)
        ny = round(cy + (y - cy) * i / steps)
        m.position = (nx, ny)
        time.sleep(delay)


def _pynput_do_click(
    button: str = "left",
    clicks: int = 1,
    hold: float = 0.033,
    interval: float = 0.05,
) -> None:
    from pynput.mouse import Button  # noqa: PLC0415
    _btn_map: dict[str, Button] = {
        "left": Button.left,
        "right": Button.right,
        "middle": Button.middle,
    }
    m = _get_pynput_mouse()
    btn = _btn_map[button]
    for i in range(clicks):
        m.press(btn)
        time.sleep(hold)
        m.release(btn)
        if i < clicks - 1:
            time.sleep(interval)


def mouse_move(x: int, y: int, duration: float = 0) -> None:
    """move cursor via absolute ev_abs; falls back to pynput if uinput is unavailable."""
    global _tracked_x, _tracked_y

    if not _uinput_available:
        _pynput_mouse_move(x, y, duration)
        return

    assert _uinput is not None

    if duration <= 0:
        _uinput.move_absolute(x, y)
        _uinput.rel_nudge()
        _tracked_x, _tracked_y = x, y
        return

    cx, cy = _get_cursor_pos()
    steps = max(2, round(duration * 60))
    delay = duration / steps

    for i in range(1, steps + 1):
        ix = round(cx + (x - cx) * i / steps)
        iy = round(cy + (y - cy) * i / steps)
        _uinput.move_absolute(ix, iy)
        time.sleep(delay)

    # single nudge at end — not per-step to avoid jitter
    _uinput.rel_nudge()
    _tracked_x, _tracked_y = x, y


def mouse_left_click() -> None:
    """left-click at the current cursor position."""
    if not _uinput_available:
        _pynput_do_click("left")
        return
    assert _uinput is not None
    _uinput.click("left")


def mouse_right_click() -> None:
    """right-click at the current cursor position."""
    if not _uinput_available:
        _pynput_do_click("right")
        return
    assert _uinput is not None
    _uinput.click("right")


def mouse_click_at(
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1,
    duration: float = 0,
    click_hold_duration: float = 0.033,
    click_interval: float = 0.05,
) -> None:
    """move to (x, y) then click via uinput (or pynput fallback)."""
    mouse_move(x, y, duration)
    if _uinput_available:
        assert _uinput is not None
        _uinput.click(button, clicks, click_hold_duration, click_interval)
    else:
        _pynput_do_click(button, clicks, click_hold_duration, click_interval)


def mouse_scroll(clicks: int) -> None:
    if not _uinput_available:
        _get_pynput_mouse().scroll(0, clicks)
        return
    assert _uinput is not None
    _uinput.scroll(clicks)


def _pynput_mouse_drag(
    x: int,
    y: int,
    pixel_x: int,
    pixel_y: int,
    button: str = "left",
    duration: float = 0.1,
) -> None:
    """pynput-based drag fallback (x11/xwayland only)."""
    from pynput.mouse import Button

    _btn_map: dict[str, Button] = {
        "left":   Button.left,
        "right":  Button.right,
        "middle": Button.middle,
    }
    m = _get_pynput_mouse()
    btn = _btn_map[button]
    tx, ty = x + pixel_x, y + pixel_y

    _pynput_mouse_move(x, y, 0)
    m.press(btn)
    time.sleep(0.033)
    _pynput_mouse_move(tx, ty, duration)
    time.sleep(0.033)
    m.release(btn)


def mouse_drag(
    x: int,
    y: int,
    pixel_x: int,
    pixel_y: int,
    button: str = "left",
    duration: float = 0.1,
) -> None:
    """drag from (x, y) by (pixel_x, pixel_y) pixels via uinput or pynput fallback."""
    if not _uinput_available:
        _pynput_mouse_drag(x, y, pixel_x, pixel_y, button, duration)
        return

    assert _uinput is not None
    tx, ty = x + pixel_x, y + pixel_y

    mouse_move(x, y)
    _uinput.press_button(button)
    time.sleep(0.033)
    mouse_move(tx, ty, duration)
    time.sleep(0.033)
    _uinput.release_button(button)


__all__ = [
    "press_key", "key_down", "key_up",
    "mouse_left_click", "mouse_right_click", "mouse_move",
    "mouse_click_at", "mouse_scroll", "mouse_drag",
]
