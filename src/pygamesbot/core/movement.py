"""generic character movement — wasd + space."""

from typing import get_args

from ..bot.bot import keybinds
from ..constants.walk_directions import (
    WALK_BACK_DIRECTIONS,
    WALK_DIRECTIONS,
    WALK_FORWARD_DIRECTIONS,
    WALK_LEFT_DIRECTIONS,
    WALK_RIGHT_DIRECTIONS,
)
from ..utils import wait
from .decorators import apply_cooldown, require_focus
from .input import hold_key, key_down, key_up, press_key


@apply_cooldown()
@require_focus
def walk(*directions: WALK_DIRECTIONS, duration: float) -> None:
    """walk in the given directions for duration seconds."""
    keys = set()

    for direction in directions:
        d = direction.lower().strip()
        if d in get_args(WALK_FORWARD_DIRECTIONS):
            keys.add(keybinds.walk_forward)
        elif d in get_args(WALK_LEFT_DIRECTIONS):
            keys.add(keybinds.walk_left)
        elif d in get_args(WALK_RIGHT_DIRECTIONS):
            keys.add(keybinds.walk_right)
        elif d in get_args(WALK_BACK_DIRECTIONS):
            keys.add(keybinds.walk_back)
        else:
            raise ValueError("Direction must be one of " + str(WALK_DIRECTIONS))

    for key in keys:
        key_down(key)

    wait(duration)

    for key in keys:
        key_up(key)


@apply_cooldown()
@require_focus
def walk_forward(duration: float) -> None:
    """walk forward for duration seconds."""
    walk("f", duration=duration)


@apply_cooldown()
@require_focus
def walk_left(duration: float) -> None:
    """walk left for duration seconds."""
    walk("l", duration=duration)


@apply_cooldown()
@require_focus
def walk_right(duration: float) -> None:
    """walk right for duration seconds."""
    walk("r", duration=duration)


@apply_cooldown()
@require_focus
def walk_back(duration: float) -> None:
    """walk backwards for duration seconds."""
    walk("b", duration=duration)


@apply_cooldown()
@require_focus
def jump(number_of_jumps: int = 1, interval: float = 0) -> None:
    """jump number_of_jumps times with interval seconds between each."""
    for i in range(number_of_jumps):
        press_key(keybinds.jump)
        if i != number_of_jumps - 1:
            wait(interval)


@apply_cooldown()
@require_focus
def jump_continuous(duration: float) -> None:
    """hold jump for duration seconds."""
    hold_key(keybinds.jump, duration=duration)


__all__ = [
    "walk",
    "walk_forward",
    "walk_left",
    "walk_right",
    "walk_back",
    "jump",
    "jump_continuous",
]
