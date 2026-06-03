from dataclasses import dataclass


@dataclass
class _BotState:
    """generic bot state — tracks cooldown guard only."""
    _COOLDOWN_SET: bool = False

    def _reset(self):
        self.__init__()


__all__ = ["_BotState"]
