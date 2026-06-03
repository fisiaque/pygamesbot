"""macos keyboard/mouse input backend — pynput for keyboard, core graphics for mouse."""

import ctypes
import time

from pynput.keyboard import Controller, Key
from pynput.mouse import Controller as MouseController

_cg = ctypes.CDLL(
    "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"
)


class _CGPoint(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]


_cg.CGEventCreate.restype          = ctypes.c_void_p
_cg.CGEventCreate.argtypes         = [ctypes.c_void_p]
_cg.CGEventGetLocation.restype     = _CGPoint
_cg.CGEventGetLocation.argtypes    = [ctypes.c_void_p]
_cg.CGEventCreateMouseEvent.restype  = ctypes.c_void_p
_cg.CGEventCreateMouseEvent.argtypes = [
    ctypes.c_void_p,
    ctypes.c_uint32,
    _CGPoint,
    ctypes.c_uint32,
]
_cg.CGEventSetIntegerValueField.restype  = None
_cg.CGEventSetIntegerValueField.argtypes = [
    ctypes.c_void_p,
    ctypes.c_uint32,
    ctypes.c_int64,
]
_cg.CGEventPost.restype   = None
_cg.CGEventPost.argtypes  = [ctypes.c_uint32, ctypes.c_void_p]
_cg.CFRelease.restype     = None
_cg.CFRelease.argtypes    = [ctypes.c_void_p]

# CGEventType constants
kCGHIDEventTap         = 0
kCGEventMouseMoved     = 5
kCGEventLeftMouseDown  = 1
kCGEventLeftMouseUp    = 2
kCGEventRightMouseDown = 3
kCGEventRightMouseUp   = 4
kCGEventOtherMouseDown = 25
kCGEventOtherMouseUp   = 26
kCGEventLeftMouseDragged  = 6
kCGEventRightMouseDragged = 7

# CGMouseButton constants
kCGMouseButtonLeft   = 0
kCGMouseButtonRight  = 1
kCGMouseButtonCenter = 2

# CGEventField constants for delta override
kCGMouseEventDeltaX = 1
kCGMouseEventDeltaY = 2

_CLICK_EVENTS: dict[str, tuple[int, int, int]] = {
    "left":   (kCGEventLeftMouseDown,  kCGEventLeftMouseUp,  kCGMouseButtonLeft),
    "right":  (kCGEventRightMouseDown, kCGEventRightMouseUp, kCGMouseButtonRight),
    "middle": (kCGEventOtherMouseDown, kCGEventOtherMouseUp, kCGMouseButtonCenter),
}


def _get_cursor_pos() -> tuple[int, int]:
    event = _cg.CGEventCreate(None)
    pt = _cg.CGEventGetLocation(event)
    _cg.CFRelease(event)
    return int(pt.x), int(pt.y)


def _post_mouse_event(
    event_type: int, x: int, y: int, button: int = kCGMouseButtonLeft
) -> None:
    pt = _CGPoint(x=float(x), y=float(y))
    event = _cg.CGEventCreateMouseEvent(None, event_type, pt, button)
    _cg.CGEventPost(kCGHIDEventTap, event)
    _cg.CFRelease(event)


def _cg_reconcile_nudge(x: int, y: int) -> None:
    """post a zero-net relative nudge to reconcile game raw-input state."""
    pt = _CGPoint(x=float(x), y=float(y))

    ev = _cg.CGEventCreateMouseEvent(None, kCGEventMouseMoved, pt, kCGMouseButtonLeft)
    _cg.CGEventSetIntegerValueField(ev, kCGMouseEventDeltaX, 1)
    _cg.CGEventSetIntegerValueField(ev, kCGMouseEventDeltaY, 0)
    _cg.CGEventPost(kCGHIDEventTap, ev)
    _cg.CFRelease(ev)

    ev = _cg.CGEventCreateMouseEvent(None, kCGEventMouseMoved, pt, kCGMouseButtonLeft)
    _cg.CGEventSetIntegerValueField(ev, kCGMouseEventDeltaX, -1)
    _cg.CGEventSetIntegerValueField(ev, kCGMouseEventDeltaY, 0)
    _cg.CGEventPost(kCGHIDEventTap, ev)
    _cg.CFRelease(ev)


def _do_click(
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1,
    hold: float = 0.033,
    interval: float = 0.05,
) -> None:
    """fire clicks button-down/up pairs via core graphics."""
    down_ev, up_ev, btn = _CLICK_EVENTS[button]
    for i in range(clicks):
        _post_mouse_event(down_ev, x, y, btn)
        time.sleep(hold)
        _post_mouse_event(up_ev, x, y, btn)
        if i < clicks - 1:
            time.sleep(interval)


# keyboard — lazy init to avoid crash on headless runners
_keyboard: Controller | None = None
_pynput_mouse: MouseController | None = None


def _get_keyboard() -> Controller:
    global _keyboard
    if _keyboard is None:
        _keyboard = Controller()
    return _keyboard


def _get_pynput_mouse() -> MouseController:
    global _pynput_mouse
    if _pynput_mouse is None:
        _pynput_mouse = MouseController()
    return _pynput_mouse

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


def _k(key: str) -> object:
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


def mouse_left_click() -> None:
    """left-click at the current cursor position."""
    x, y = _get_cursor_pos()
    _do_click(x, y, "left")


def mouse_right_click() -> None:
    """right-click at the current cursor position."""
    x, y = _get_cursor_pos()
    _do_click(x, y, "right")


def mouse_move(x: int, y: int, duration: float = 0) -> None:
    """move cursor via CGEventMouseMoved; fires a reconciliation nudge after."""
    if duration <= 0:
        _post_mouse_event(kCGEventMouseMoved, x, y)
        _cg_reconcile_nudge(x, y)
        return

    cx, cy = _get_cursor_pos()
    steps = max(2, round(duration * 60))
    delay = duration / steps

    for i in range(1, steps + 1):
        nx = round(cx + (x - cx) * i / steps)
        ny = round(cy + (y - cy) * i / steps)
        _post_mouse_event(kCGEventMouseMoved, nx, ny)
        time.sleep(delay)

    # single nudge at end — not per-step to avoid jitter
    _cg_reconcile_nudge(x, y)


def mouse_click_at(
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1,
    duration: float = 0,
    click_hold_duration: float = 0.033,
    click_interval: float = 0.05,
) -> None:
    """move to (x, y) then click using core graphics events."""
    mouse_move(x, y, duration)
    _do_click(x, y, button, clicks, click_hold_duration, click_interval)


def mouse_scroll(clicks: int) -> None:
    _get_pynput_mouse().scroll(0, clicks * 3)  # 3 lines per notch


def mouse_drag(
    x: int,
    y: int,
    pixel_x: int,
    pixel_y: int,
    button: str = "left",
    duration: float = 0.1,
) -> None:
    """drag from (x, y) by (pixel_x, pixel_y) using core graphics drag events."""
    down_ev, up_ev, btn = _CLICK_EVENTS[button]
    drag_ev = kCGEventLeftMouseDragged if button == "left" else kCGEventRightMouseDragged

    tx, ty = x + pixel_x, y + pixel_y

    _post_mouse_event(down_ev, x, y, btn)
    time.sleep(0.033)

    if duration <= 0:
        _post_mouse_event(drag_ev, tx, ty, btn)
    else:
        steps = max(2, round(duration * 60))
        delay = duration / steps
        for i in range(1, steps + 1):
            nx = round(x + pixel_x * i / steps)
            ny = round(y + pixel_y * i / steps)
            _post_mouse_event(drag_ev, nx, ny, btn)
            time.sleep(delay)

    time.sleep(0.033)
    _post_mouse_event(up_ev, tx, ty, btn)
    _cg_reconcile_nudge(tx, ty)


__all__ = [
    "press_key", "key_down", "key_up",
    "mouse_left_click", "mouse_right_click", "mouse_move",
    "mouse_click_at", "mouse_scroll", "mouse_drag",
]
