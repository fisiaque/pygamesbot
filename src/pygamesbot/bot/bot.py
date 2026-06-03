"""global bot singletons and the target() function."""

from .keybinds import _BotKeybinds
from .options import _BotOptions
from .state import _BotState

state = _BotState()
keybinds = _BotKeybinds()
options = _BotOptions()

# active targeting — set by bot.target()
_target_title: str | None = None
_target_process: str | None = None


def target(title: str | None = None, process_name: str | None = None) -> None:
    """set the game window to control by title and/or process name."""
    global _target_title, _target_process
    _target_title = title
    _target_process = process_name


def get_target() -> tuple:
    """return the current (title, process_name) targeting tuple."""
    return (_target_title, _target_process)


__all__ = ["state", "keybinds", "options", "target", "get_target"]
