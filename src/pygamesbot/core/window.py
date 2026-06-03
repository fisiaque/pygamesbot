"""generic window management — focus, geometry, and resize."""

from typing import Any

from ..bot.bot import get_target
from ..exceptions import NoGameWindowException
from ..platform.dispatcher import (
    find_game_window,
    force_focus_window,
    wait_for_window_focus,
)
from ..platform.dispatcher import (
    get_window_rect as _platform_get_rect,
)
from ..platform.dispatcher import (
    set_window_geometry as _platform_set_geometry,
)


def wait_for_focus(take_away_focus: bool = True) -> Any:
    """block until the targeted game window comes into focus."""
    title, process_name = get_target()
    return wait_for_window_focus(
        title=title,
        process_name=process_name,
        take_away_focus=take_away_focus,
    )


def force_focus(take_away_focus: bool = True) -> Any:
    """actively bring the targeted game window to the foreground immediately."""
    hwnd = _resolve_hwnd()
    return force_focus_window(hwnd, take_away_focus=take_away_focus)


def _resolve_hwnd(hwnd: Any | None = None) -> Any:
    """resolve a window handle from the given value or the current target."""
    if hwnd is not None:
        return hwnd
    title, process_name = get_target()
    handle = find_game_window(title=title, process_name=process_name)
    if handle is None:
        desc = " / ".join(filter(None, [title, process_name])) or "any game"
        raise NoGameWindowException(
            f'Could not find a window for "{desc}". '
            f'Make sure the game is open and bot.target() is set correctly.'
        )
    return handle


def get_window_rect(hwnd: Any | None = None) -> tuple[int, int, int, int] | None:
    """return (x, y, width, height) of the targeted game window, or None."""
    return _platform_get_rect(_resolve_hwnd(hwnd))


def set_window_geometry(
    x: int,
    y: int,
    width: int,
    height: int,
    hwnd: Any | None = None,
) -> None:
    """move and resize the targeted game window in one call."""
    _platform_set_geometry(_resolve_hwnd(hwnd), x, y, width, height)


def move_window(x: int, y: int, hwnd: Any | None = None) -> None:
    """move the targeted game window without changing its size."""
    handle = _resolve_hwnd(hwnd)
    rect = _platform_get_rect(handle)
    if rect is None:
        raise NoGameWindowException("Could not get window size to preserve it during move.")
    _, _, w, h = rect
    _platform_set_geometry(handle, x, y, w, h)


def resize_window(width: int, height: int, hwnd: Any | None = None) -> None:
    """resize the targeted game window without moving it."""
    handle = _resolve_hwnd(hwnd)
    rect = _platform_get_rect(handle)
    if rect is None:
        raise NoGameWindowException("Could not get window position to preserve it during resize.")
    x, y, _, _ = rect
    _platform_set_geometry(handle, x, y, width, height)


__all__ = [
    "wait_for_focus",
    "force_focus",
    "get_window_rect",
    "set_window_geometry",
    "move_window",
    "resize_window",
]
