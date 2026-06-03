"""roblox-specific bot features — chat, reset, equip, join/leave, ui nav, api."""

import typing
from dataclasses import dataclass
from typing import get_args

import requests

from ..bot.bot import state
from ..constants import KEYBOARD_KEYS
from ..constants.ui_actions import (
    UI_ACTIONS,
    UI_CLICK_ACTIONS,
    UI_NAVIGATE_DOWN_ACTIONS,
    UI_NAVIGATE_LEFT_ACTIONS,
    UI_NAVIGATE_RIGHT_ACTIONS,
    UI_NAVIGATE_UP_ACTIONS,
)
from ..core.decorators import apply_cooldown, require_focus
from ..core.input import press_key
from ..utils import _paste_text, open_uri, wait


@dataclass
class _RobloxKeybinds:
    """roblox-specific keybinds; override any value to match your settings."""
    open_chat: KEYBOARD_KEYS = "/"
    toggle_inventory: KEYBOARD_KEYS = "i"
    toggle_shift_lock: KEYBOARD_KEYS = "shift"
    toggle_ui_navigation: KEYBOARD_KEYS = "\\"
    ui_navigate_up: KEYBOARD_KEYS = "up"
    ui_navigate_down: KEYBOARD_KEYS = "down"
    ui_navigate_left: KEYBOARD_KEYS = "left"
    ui_navigate_right: KEYBOARD_KEYS = "right"
    ui_click: KEYBOARD_KEYS = "enter"


@dataclass
class _RobloxState:
    """tracks toggleable roblox-specific states."""
    _UI_NAV_ENABLED: bool = False
    _SHIFT_LOCK_ENABLED: bool = False
    _INVENTORY_OPEN: bool = False
    _AUTO_UI_NAV_MODE: bool = False

    def is_ui_nav_enabled(self) -> bool:
        return self._UI_NAV_ENABLED

    def is_shift_lock_enabled(self) -> bool:
        return self._SHIFT_LOCK_ENABLED

    def is_inventory_open(self) -> bool:
        return self._INVENTORY_OPEN

    def reset(self):
        self.__init__()


# singletons — import as roblox.keybinds / roblox.roblox_state
keybinds = _RobloxKeybinds()
roblox_state = _RobloxState()


def resets_state(fn):
    """reset both generic bot state and roblox state after the function runs."""
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        finally:
            state._reset()
            roblox_state.reset()
    return wrapper


def _build_roblox_uri(
    place_id: int | None = None,
    user_id: int | None = None,
    link_code: str | None = None,
    game_instance_id: str | None = None,
    type: str | None = None,
) -> str:
    params = []
    if place_id:
        params.append(f"placeId={place_id}")
    if user_id:
        params.append(f"userId={user_id}")
    if link_code:
        params.append(f"linkCode={link_code}")
    if game_instance_id:
        params.append(f"gameInstanceId={game_instance_id}")
    if type:
        params.append(f"type={type}")
    return "roblox://experiences/start?" + "&".join(params)


@apply_cooldown()
@require_focus
def chat(message: str, interval: float = 0) -> None:
    """send a chat message in roblox."""
    press_key(keybinds.open_chat)
    wait(interval)
    _paste_text(message)
    wait(interval)
    press_key("enter")


@apply_cooldown()
@require_focus
@resets_state
def reset_player(interval: float = 0) -> None:
    """reset the roblox character via the escape menu."""
    press_key("esc")
    wait(interval)
    press_key("r")
    wait(interval)
    press_key("enter")


@apply_cooldown()
@require_focus
def equip_slot(slot: int) -> None:
    """equip a hotbar slot (1–9)."""
    if not 1 <= slot <= 9:
        raise ValueError("Slot must be between 1 and 9.")
    press_key(str(slot))


@apply_cooldown()
@require_focus
def toggle_shift_lock() -> None:
    """toggle roblox shift lock (camera lock mode)."""
    roblox_state._SHIFT_LOCK_ENABLED = not roblox_state.is_shift_lock_enabled()
    press_key(keybinds.toggle_shift_lock)


@apply_cooldown()
@require_focus
def enable_shift_lock() -> None:
    """enable shift lock; no-op if already enabled."""
    if not roblox_state.is_shift_lock_enabled():
        toggle_shift_lock()


@apply_cooldown()
@require_focus
def disable_shift_lock() -> None:
    """disable shift lock; no-op if already disabled."""
    if roblox_state.is_shift_lock_enabled():
        toggle_shift_lock()


@apply_cooldown()
@require_focus
def toggle_inventory() -> None:
    """open or close the roblox inventory/backpack."""
    roblox_state._INVENTORY_OPEN = not roblox_state.is_inventory_open()
    press_key(keybinds.toggle_inventory)


@apply_cooldown()
@require_focus
def open_inventory() -> None:
    """open the inventory; no-op if already open."""
    if not roblox_state.is_inventory_open():
        toggle_inventory()


@apply_cooldown()
@require_focus
def close_inventory() -> None:
    """close the inventory; no-op if already closed."""
    if roblox_state.is_inventory_open():
        toggle_inventory()


@apply_cooldown()
@require_focus
@resets_state
def leave_game(interval: float = 0) -> None:
    """leave the current roblox game via the escape menu."""
    press_key("esc")
    wait(interval)
    press_key("l")
    wait(interval)
    press_key("enter")


@apply_cooldown()
@resets_state
def join_game(game_id: int) -> None:
    """launch and join a roblox game by place id."""
    uri = _build_roblox_uri(place_id=game_id, type="InGame")
    open_uri(uri)


@apply_cooldown()
@resets_state
def join_user(user_id: int) -> None:
    """follow and join a roblox user's game (requires follow permission)."""
    uri = _build_roblox_uri(user_id=user_id, type="FollowUser")
    open_uri(uri)


@apply_cooldown()
@resets_state
def join_private_server(game_id: int, private_server_link_code: str) -> None:
    """join a roblox private server by its link code."""
    uri = _build_roblox_uri(
        place_id=game_id,
        link_code=private_server_link_code,
        type="InGame",
    )
    open_uri(uri)


@apply_cooldown()
@resets_state
def join_server(game_id: int, job_id: str) -> None:
    """join a specific roblox server by job id."""
    uri = _build_roblox_uri(place_id=game_id, game_instance_id=job_id, type="InGame")
    open_uri(uri)


@apply_cooldown()
@require_focus
def toggle_ui_navigation() -> None:
    """toggle roblox ui navigation mode on/off."""
    roblox_state._UI_NAV_ENABLED = not roblox_state.is_ui_nav_enabled()
    press_key(keybinds.toggle_ui_navigation)


@apply_cooldown()
@require_focus
def enable_ui_navigation() -> None:
    """enable ui navigation mode; no-op if already enabled."""
    if not roblox_state.is_ui_nav_enabled():
        toggle_ui_navigation()


@apply_cooldown()
@require_focus
def disable_ui_navigation() -> None:
    """disable ui navigation mode; no-op if already disabled."""
    if roblox_state.is_ui_nav_enabled():
        toggle_ui_navigation()


def _ui_nav_guard(fn):
    """auto-enable ui nav before the call and restore state after."""
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not roblox_state._AUTO_UI_NAV_MODE:
            return fn(*args, **kwargs)
        original = roblox_state.is_ui_nav_enabled()
        if not original:
            toggle_ui_navigation()
        try:
            return fn(*args, **kwargs)
        finally:
            if roblox_state.is_ui_nav_enabled() != original:
                toggle_ui_navigation()
    return wrapper


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_navigate(*actions: UI_ACTIONS) -> None:
    """execute roblox ui navigation actions (up/down/left/right/click) in order."""
    for action in actions:
        a = action.lower().strip()
        if a in get_args(UI_NAVIGATE_UP_ACTIONS):
            press_key(keybinds.ui_navigate_up)
        elif a in get_args(UI_NAVIGATE_LEFT_ACTIONS):
            press_key(keybinds.ui_navigate_left)
        elif a in get_args(UI_NAVIGATE_RIGHT_ACTIONS):
            press_key(keybinds.ui_navigate_right)
        elif a in get_args(UI_NAVIGATE_DOWN_ACTIONS):
            press_key(keybinds.ui_navigate_down)
        elif a in get_args(UI_CLICK_ACTIONS):
            press_key(keybinds.ui_click)
        else:
            raise ValueError("Action must be one of " + str(UI_ACTIONS))


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_navigate_up(times: int = 1) -> None:
    """navigate up in a roblox ui menu."""
    for _ in range(times):
        press_key(keybinds.ui_navigate_up)


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_navigate_down(times: int = 1) -> None:
    """navigate down in a roblox ui menu."""
    for _ in range(times):
        press_key(keybinds.ui_navigate_down)


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_navigate_left(times: int = 1) -> None:
    """navigate left in a roblox ui menu."""
    for _ in range(times):
        press_key(keybinds.ui_navigate_left)


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_navigate_right(times: int = 1) -> None:
    """navigate right in a roblox ui menu."""
    for _ in range(times):
        press_key(keybinds.ui_navigate_right)


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_click() -> None:
    """click/select the currently highlighted roblox ui element."""
    press_key(keybinds.ui_click)


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_scroll_up(ticks: int, interval: float = 0.1) -> None:
    """scroll up through a roblox ui list."""
    for _ in range(ticks):
        press_key("pageup")
        wait(interval)


@apply_cooldown()
@require_focus
@_ui_nav_guard
def ui_scroll_down(ticks: int, interval: float = 0.1) -> None:
    """scroll down through a roblox ui list."""
    for _ in range(ticks):
        press_key("pagedown")
        wait(interval)


def find_servers(
    game_id: int,
    limit: typing.Literal[10, 25, 50, 100] = 10,
    descending: bool = True,
    ignore_full_servers: bool = True,
) -> list[str]:
    """query the roblox api for available server job ids; raises on http/api errors."""
    url = (
        f"https://games.roblox.com/v1/games/{game_id}/servers/Public"
        f"?sortOrder={'Desc' if descending else 'Asc'}"
        f"&excludeFullGames={'true' if ignore_full_servers else 'false'}"
        f"&limit={limit}"
    )
    response = requests.get(url)
    data = response.json()

    if "errors" in data:
        raise ValueError(f"Roblox API error: {data['errors']}")

    response.raise_for_status()

    if "data" not in data:
        raise ValueError("Unexpected Roblox API response format.")

    return [entry["id"] for entry in data["data"]]


def get_game_info(game_id: int) -> dict:
    """fetch basic info about a roblox game by place id; returns empty dict on failure."""
    try:
        # resolve place id → universe id, then fetch game details
        places_resp = requests.get(f"https://apis.roblox.com/universes/v1/places/{game_id}/universe")
        universe_id = places_resp.json().get("universeId")
        if not universe_id:
            return {}
        data = requests.get(f"https://games.roblox.com/v1/games?universeIds={universe_id}").json()
        if "data" in data and data["data"]:
            return data["data"][0]
    except Exception:
        pass
    return {}


__all__ = [
    "chat", "reset_player", "equip_slot",
    "toggle_shift_lock", "enable_shift_lock", "disable_shift_lock",
    "toggle_inventory", "open_inventory", "close_inventory",
    "toggle_ui_navigation", "enable_ui_navigation", "disable_ui_navigation",
    "ui_navigate", "ui_navigate_up", "ui_navigate_down",
    "ui_navigate_left", "ui_navigate_right", "ui_click",
    "ui_scroll_up", "ui_scroll_down",
    "leave_game", "join_game", "join_user", "join_private_server", "join_server",
    "find_servers", "get_game_info",
]
