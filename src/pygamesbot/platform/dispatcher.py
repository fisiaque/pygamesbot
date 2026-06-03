"""Loads the correct platform backends at runtime."""

from . import assert_supported, is_linux, is_mac, is_windows

assert_supported()

if is_windows():
    from .input_windows import (
        key_down as _key_down,
    )
    from .input_windows import (
        key_up as _key_up,
    )
    from .input_windows import (
        mouse_click_at as _mouse_click_at,
    )
    from .input_windows import (
        mouse_drag as _mouse_drag,
    )
    from .input_windows import (
        mouse_left_click as _mouse_left_click,
    )
    from .input_windows import (
        mouse_move as _mouse_move,
    )
    from .input_windows import (
        mouse_right_click as _mouse_right_click,
    )
    from .input_windows import (
        mouse_scroll as _mouse_scroll,
    )
    from .input_windows import (
        press_key as _press_key,
    )
    from .window_windows import (
        capture_window,
        find_game_window,
        focus_window,
        force_focus_window,
        get_client_origin,
        get_current_focused_window,
        get_window_rect,
        is_window_focused,
        restore_window_focus,
        set_window_geometry,
        wait_for_window_focus,
    )

elif is_mac():
    from .input_mac import (
        key_down as _key_down,
    )
    from .input_mac import (
        key_up as _key_up,
    )
    from .input_mac import (
        mouse_click_at as _mouse_click_at,
    )
    from .input_mac import (  # type: ignore[no-redef]
        mouse_drag as _mouse_drag,
    )
    from .input_mac import (
        mouse_left_click as _mouse_left_click,
    )
    from .input_mac import (
        mouse_move as _mouse_move,
    )
    from .input_mac import (
        mouse_right_click as _mouse_right_click,
    )
    from .input_mac import (
        mouse_scroll as _mouse_scroll,
    )
    from .input_mac import (  # type: ignore[no-redef]
        press_key as _press_key,
    )
    from .window_mac import (  # type: ignore[no-redef,assignment]
        capture_window,
        find_game_window,
        focus_window,
        force_focus_window,
        get_client_origin,
        get_current_focused_window,
        get_window_rect,
        is_window_focused,
        restore_window_focus,
        set_window_geometry,
        wait_for_window_focus,
    )

elif is_linux():
    from .input_linux import (
        key_down as _key_down,
    )
    from .input_linux import (
        key_up as _key_up,
    )
    from .input_linux import (
        mouse_click_at as _mouse_click_at,
    )
    from .input_linux import (  # type: ignore[no-redef]
        mouse_drag as _mouse_drag,
    )
    from .input_linux import (
        mouse_left_click as _mouse_left_click,
    )
    from .input_linux import (
        mouse_move as _mouse_move,
    )
    from .input_linux import (
        mouse_right_click as _mouse_right_click,
    )
    from .input_linux import (
        mouse_scroll as _mouse_scroll,
    )
    from .input_linux import (  # type: ignore[no-redef]
        press_key as _press_key,
    )
    from .window_linux import (  # type: ignore[no-redef,assignment]
        capture_window,
        find_game_window,
        focus_window,
        force_focus_window,
        get_client_origin,
        get_current_focused_window,
        get_window_rect,
        is_window_focused,
        restore_window_focus,
        set_window_geometry,
        wait_for_window_focus,
    )


def platform_press_key(key: str) -> None:
    _press_key(key)

def platform_key_down(key: str) -> None:
    _key_down(key)

def platform_key_up(key: str) -> None:
    _key_up(key)

def platform_mouse_left_click() -> None:
    _mouse_left_click()

def platform_mouse_right_click() -> None:
    _mouse_right_click()

def platform_mouse_move(x: int, y: int, duration: float = 0) -> None:
    _mouse_move(x, y, duration)

def platform_mouse_click_at(
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1,
    duration: float = 0,
    click_hold_duration: float = 0.033,
    click_interval: float = 0.05,
) -> None:
    _mouse_click_at(x, y, button, clicks, duration, click_hold_duration, click_interval)

def platform_mouse_scroll(clicks: int) -> None:
    _mouse_scroll(clicks)

def platform_mouse_drag(
    x: int,
    y: int,
    pixel_x: int,
    pixel_y: int,
    button: str = "left",
    duration: float = 0.1,
) -> None:
    _mouse_drag(x, y, pixel_x, pixel_y, button, duration)


__all__ = [
    "find_game_window",
    "is_window_focused",
    "focus_window",
    "force_focus_window",
    "restore_window_focus",
    "get_current_focused_window",
    "wait_for_window_focus",
    "get_window_rect",
    "get_client_origin",
    "set_window_geometry",
    "capture_window",
    "platform_press_key",
    "platform_key_down",
    "platform_key_up",
    "platform_mouse_left_click",
    "platform_mouse_right_click",
    "platform_mouse_move",
    "platform_mouse_click_at",
    "platform_mouse_scroll",
    "platform_mouse_drag",
]