from typing import Literal

UI_NAVIGATE_UP_ACTIONS    = Literal["up", "u"]
UI_NAVIGATE_DOWN_ACTIONS  = Literal["down", "d"]
UI_NAVIGATE_LEFT_ACTIONS  = Literal["left", "l"]
UI_NAVIGATE_RIGHT_ACTIONS = Literal["right", "r"]
UI_CLICK_ACTIONS          = Literal["click", "c", "select", "enter"]

UI_ACTIONS = Literal[
    "up", "u",
    "down", "d",
    "left", "l",
    "right", "r",
    "click", "c", "select", "enter",
]

__all__ = [
    "UI_ACTIONS",
    "UI_NAVIGATE_UP_ACTIONS",
    "UI_NAVIGATE_DOWN_ACTIONS",
    "UI_NAVIGATE_LEFT_ACTIONS",
    "UI_NAVIGATE_RIGHT_ACTIONS",
    "UI_CLICK_ACTIONS",
]
