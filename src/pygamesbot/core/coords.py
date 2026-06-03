"""coordinate-space translation helpers (screen / window / client)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..bot.bot import get_target, options
from ..bot.options import CoordMode
from ..platform.dispatcher import (
    find_game_window,
    get_client_origin,
    get_window_rect,
)

if TYPE_CHECKING:
    pass


def _get_hwnd() -> Any | None:
    hwnd = options.target_window_handle
    if hwnd is not None:
        return hwnd
    title, process_name = get_target()
    if title or process_name:
        return find_game_window(title=title, process_name=process_name)
    return None


def get_window_origin() -> tuple[int, int]:
    """return (screen_x, screen_y) of the game window's top-left corner."""
    hwnd = _get_hwnd()
    if hwnd is not None:
        rect = get_window_rect(hwnd)
        if rect:
            return rect[0], rect[1]
    return 0, 0


def get_client_screen_origin() -> tuple[int, int]:
    """return (screen_x, screen_y) of the game window's client-area origin."""
    hwnd = _get_hwnd()
    if hwnd is not None:
        return get_client_origin(hwnd)
    return 0, 0


def to_screen(x: int, y: int, mode: CoordMode | None = None) -> tuple[int, int]:
    """convert (x, y) from the active coord-mode space into screen coordinates."""
    effective = mode if mode is not None else options.coord_mode

    if effective is CoordMode.SCREEN:
        return x, y

    if effective is CoordMode.WINDOW:
        ox, oy = get_window_origin()
        return x + ox, y + oy

    # client mode
    ox, oy = get_client_screen_origin()
    return x + ox, y + oy


def from_screen(sx: int, sy: int, mode: CoordMode | None = None) -> tuple[int, int]:
    """convert screen coordinates back into the active coord-mode space."""
    effective = mode if mode is not None else options.coord_mode

    if effective is CoordMode.SCREEN:
        return sx, sy

    if effective is CoordMode.WINDOW:
        ox, oy = get_window_origin()
        return sx - ox, sy - oy

    # client mode
    ox, oy = get_client_screen_origin()
    return sx - ox, sy - oy


__all__ = [
    "to_screen",
    "from_screen",
    "get_window_origin",
    "get_client_screen_origin",
]
