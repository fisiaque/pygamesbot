from typing import Literal

WALK_FORWARD_DIRECTIONS = Literal["forward", "f", "front", "w"]
WALK_BACK_DIRECTIONS    = Literal["back", "b", "backward", "backwards", "s"]
WALK_LEFT_DIRECTIONS    = Literal["left", "l", "a"]
WALK_RIGHT_DIRECTIONS   = Literal["right", "r", "d"]

WALK_DIRECTIONS = Literal[
    "forward", "f", "front", "w",
    "back", "b", "backward", "backwards", "s",
    "left", "l", "a",
    "right", "r", "d",
]

__all__ = [
    "WALK_DIRECTIONS",
    "WALK_FORWARD_DIRECTIONS",
    "WALK_BACK_DIRECTIONS",
    "WALK_LEFT_DIRECTIONS",
    "WALK_RIGHT_DIRECTIONS",
]
