from ..constants import KEYBOARD_KEYS
from ..utils import _failsafe, parse_special_key_for_pynput


class _BotKeybinds:
    """configurable keybinds for generic bot actions."""

    def __init__(self):
        self._FAILSAFE_HOTKEY = "<ctrl>+m"
        self._listener = None
        self._setup_failsafe()

        # movement keys
        self.walk_forward: KEYBOARD_KEYS = "w"
        self.walk_back: KEYBOARD_KEYS = "s"
        self.walk_left: KEYBOARD_KEYS = "a"
        self.walk_right: KEYBOARD_KEYS = "d"
        self.jump: KEYBOARD_KEYS = "space"

    def _setup_failsafe(self):
        if self._listener:
            self._listener.stop()

        try:
            from pynput import keyboard as pynput_keyboard  # deferred — requires display on linux
        except Exception:
            return  # no display available (headless ci) — skip listener

        def on_activate():
            _failsafe()

        self._listener = pynput_keyboard.GlobalHotKeys(
            {self._FAILSAFE_HOTKEY: on_activate}
        )
        self._listener.daemon = True
        self._listener.start()

    def set_failsafe_hotkey(self, *keys: KEYBOARD_KEYS) -> None:
        """change the failsafe hotkey combination."""
        parsed = [parse_special_key_for_pynput(k) for k in keys]
        self._FAILSAFE_HOTKEY = "+".join(parsed)
        self._setup_failsafe()


__all__ = ["_BotKeybinds"]
