"""decorators for pygamesbot core functions."""

import typing
from functools import wraps

from ..bot.bot import get_target, options, state
from ..exceptions import NoGameWindowException
from ..platform.dispatcher import (
    find_game_window,
    focus_window,
    get_current_focused_window,
    is_window_focused,
    restore_window_focus,
)
from ..utils import wait


def require_focus(fn):
    """ensure the target game window is in focus before running the decorated function."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        title, process_name = get_target()
        explicit_handle = options.target_window_handle

        if explicit_handle is not None:
            already_focused = is_window_focused(hwnd=explicit_handle)
        else:
            already_focused = is_window_focused(title=title, process_name=process_name)

        if already_focused:
            return fn(*args, **kwargs)

        if not options.force_focus:
            return None

        hwnd = explicit_handle if explicit_handle is not None else find_game_window(
            title=title, process_name=process_name
        )

        if hwnd is None:
            target_desc = " / ".join(filter(None, [title, process_name])) or "any game"
            raise NoGameWindowException(
                f'Could not find a window for "{target_desc}". '
                f'Make sure the game is open and use bot.target() to set the correct title/process.'
            )

        previous_window = get_current_focused_window()
        focus_window(hwnd, maximize=options.maximize_window)

        retv = fn(*args, **kwargs)

        if options.restore_focus_after_action and previous_window:
            restore_window_focus(previous_window)

        return retv

    return wrapper


def resets_state(fn):
    """reset bot internal state after the decorated function runs."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        finally:
            state._reset()

    return wrapper


def apply_cooldown(per_key: bool = False) -> typing.Callable:
    """apply action or per-key cooldown after the decorated function runs."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            delay = options.key_press_cooldown if per_key else options.action_cooldown
            if delay:
                wait(delay)
            return result

        return wrapper

    return decorator


__all__ = [
    "require_focus",
    "resets_state",
    "apply_cooldown",
]
