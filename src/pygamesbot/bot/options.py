import dataclasses
from dataclasses import dataclass, field, fields
from enum import Enum
from typing import Any


class AssetBaseMode(Enum):
    GLOBAL = "global"   # cwd
    LOCAL = "local"     # script directory
    CUSTOM = "custom"   # user-provided path


class CoordMode(Enum):
    """coordinate space used by mouse and image functions (screen / window / client)."""

    SCREEN = "Screen"
    WINDOW = "Window"
    CLIENT = "Client"


@dataclass
class _BotOptions:
    maximize_window: bool = False
    """maximize the target window when focusing."""

    restore_focus_after_action: bool = False
    """restore focus to the previous window after every action."""

    action_cooldown: float = 0
    """cooldown in seconds after every action."""

    force_focus: bool = True
    """auto-focus the game window before each action."""

    key_press_cooldown: float = 0
    """cooldown in seconds after every key press."""

    click_hold_duration: float = 0.033
    """seconds the mouse button is held per click."""

    click_interval: float = 0.05
    """seconds between consecutive clicks when clicks > 1."""

    target_window_handle: Any | None = None
    """override targeting with a specific platform window handle."""

    coord_mode: CoordMode = field(default_factory=lambda: CoordMode.SCREEN)
    """coordinate space for all mouse and image functions."""

    asset_base_mode: AssetBaseMode = field(default_factory=lambda: AssetBaseMode.LOCAL)
    asset_base_dir: Any | None = None
    """base directory for asset resolution."""

    def _reset(self) -> None:
        """reset all fields to defaults."""
        for f in fields(self):
            if f.default is not dataclasses.MISSING:
                object.__setattr__(self, f.name, f.default)
            elif f.default_factory is not dataclasses.MISSING:  # type: ignore[misc]
                object.__setattr__(self, f.name, f.default_factory())  # type: ignore[misc]


__all__ = ["_BotOptions", "CoordMode", "AssetBaseMode"]
