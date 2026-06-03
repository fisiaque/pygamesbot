"""pygamesbot — cross-platform game automation library."""

from .bot.bot import get_target, keybinds, options, state, target
from .bot.options import CoordMode
from .core import *  # noqa: F403
from .core import __all__ as _core__all__
from .core.hotkey import HotkeyManager, is_stopped, register
from .core.pixel import ColorInput
from .exceptions import GameLaunchException, ImageTimeoutExpired, NoGameWindowException
from .utils import launch_executable, open_uri, wait

__all__ = [
    "state", "keybinds", "options", "target", "get_target",
    "CoordMode",
    *_core__all__,
    "ColorInput",
    "wait", "open_uri", "launch_executable",
    "NoGameWindowException", "ImageTimeoutExpired", "GameLaunchException",
    "HotkeyManager", "register", "is_stopped",
]
