"""generic keyboard and mouse input functions."""

from ..bot.bot import options
from ..constants import KEYBOARD_KEYS
from ..platform.dispatcher import (
    platform_key_down,
    platform_key_up,
    platform_mouse_click_at,
    platform_mouse_drag,
    platform_mouse_left_click,
    platform_mouse_move,
    platform_mouse_right_click,
    platform_mouse_scroll,
    platform_press_key,
)
from ..utils import wait
from .coords import to_screen
from .decorators import apply_cooldown, require_focus


@apply_cooldown()
@apply_cooldown(per_key=True)
@require_focus
def press_key(*keys: KEYBOARD_KEYS) -> None:
    """press the given keys in order."""
    for key in keys:
        platform_press_key(key)


@apply_cooldown()
@require_focus
def hold_key(*keys: KEYBOARD_KEYS, duration: float) -> None:
    """hold the given keys simultaneously for duration seconds."""
    key_down(*keys)
    wait(duration)
    key_up(*keys)


keyboard_action = press_key
hold_keyboard_action = hold_key


@apply_cooldown()
@require_focus
def key_down(*keys: KEYBOARD_KEYS) -> None:
    """press and hold keys without releasing."""
    for key in keys:
        platform_key_down(key)


@apply_cooldown()
@apply_cooldown(per_key=True)
@require_focus
def key_up(*keys: KEYBOARD_KEYS) -> None:
    """release the given keys."""
    for key in keys:
        platform_key_up(key)


@apply_cooldown()
@apply_cooldown(per_key=True)
@require_focus
def mouse_left_click() -> None:
    """left-click at the current mouse position."""
    platform_mouse_left_click()


@apply_cooldown()
@apply_cooldown(per_key=True)
@require_focus
def mouse_right_click() -> None:
    """right-click at the current mouse position."""
    platform_mouse_right_click()


@apply_cooldown()
@require_focus
def mouse_move(x: int, y: int, duration: float = 0) -> None:
    """move the mouse to (x, y) in the active coord-mode space."""
    sx, sy = to_screen(x, y)
    platform_mouse_move(sx, sy, duration)


@apply_cooldown()
@require_focus
def mouse_click_at(
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1,
    duration: float = 0,
    click_hold_duration: float | None = None,
    click_interval: float | None = None,
) -> None:
    """move to (x, y) and click using low-level platform input."""
    sx, sy = to_screen(x, y)
    hold = click_hold_duration if click_hold_duration is not None else options.click_hold_duration
    interval = click_interval if click_interval is not None else options.click_interval
    platform_mouse_click_at(sx, sy, button, clicks, duration, hold, interval)


@apply_cooldown()
@require_focus
def mouse_scroll(clicks: int) -> None:
    """scroll the mouse wheel; positive = up, negative = down."""
    platform_mouse_scroll(clicks)


@apply_cooldown()
@require_focus
def mouse_drag(
    x: int,
    y: int,
    pixel_x: int,
    pixel_y: int,
    button: str = "left",
    duration: float = 0.1,
) -> None:
    """click-and-drag from (x, y) by (pixel_x, pixel_y) pixels."""
    sx, sy = to_screen(x, y)
    platform_mouse_drag(sx, sy, pixel_x, pixel_y, button, duration)


__all__ = [
    "press_key",
    "hold_key",
    "keyboard_action",
    "hold_keyboard_action",
    "key_down",
    "key_up",
    "mouse_left_click",
    "mouse_right_click",
    "mouse_move",
    "mouse_click_at",
    "mouse_scroll",
    "mouse_drag",
]
