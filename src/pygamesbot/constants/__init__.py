"""pygamesbot constants — keyboard keys, walk directions, UI actions."""

from typing import Literal

from .ui_actions import (
    UI_ACTIONS,
    UI_CLICK_ACTIONS,
    UI_NAVIGATE_DOWN_ACTIONS,
    UI_NAVIGATE_LEFT_ACTIONS,
    UI_NAVIGATE_RIGHT_ACTIONS,
    UI_NAVIGATE_UP_ACTIONS,
)
from .walk_directions import (
    WALK_BACK_DIRECTIONS,
    WALK_DIRECTIONS,
    WALK_FORWARD_DIRECTIONS,
    WALK_LEFT_DIRECTIONS,
    WALK_RIGHT_DIRECTIONS,
)

KEYBOARD_KEYS = Literal[
    "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m",
    "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    "f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12",
    "enter", "return", "esc", "escape", "space", "tab",
    "backspace", "delete", "del", "insert",
    "shift", "shiftleft", "shiftright",
    "ctrl", "ctrlleft", "ctrlright",
    "alt", "altleft", "altright",
    "win", "command", "option", "optionleft", "optionright",
    "up", "down", "left", "right",
    "home", "end", "pageup", "pagedown", "pgup", "pgdn",
    "capslock", "numlock", "scrolllock",
    "printscreen", "pause",
    "\\", "/", ".", ",", ";", "'", "[", "]", "-", "=", "`",
]

__all__ = [
    "KEYBOARD_KEYS",
    "WALK_DIRECTIONS",
    "WALK_FORWARD_DIRECTIONS",
    "WALK_BACK_DIRECTIONS",
    "WALK_LEFT_DIRECTIONS",
    "WALK_RIGHT_DIRECTIONS",
    "UI_ACTIONS",
    "UI_NAVIGATE_UP_ACTIONS",
    "UI_NAVIGATE_DOWN_ACTIONS",
    "UI_NAVIGATE_LEFT_ACTIONS",
    "UI_NAVIGATE_RIGHT_ACTIONS",
    "UI_CLICK_ACTIONS",
]
