"""screen image recognition — window-targeted with optional region search."""

import time
import typing

import pyscreeze

from ..bot.bot import get_target, options
from ..exceptions import ImageTimeoutExpired
from ..platform import is_windows
from ..platform.dispatcher import (
    capture_window,
    find_game_window,
)
from ..utils import resolve_asset_path, wait
from .coords import from_screen, get_window_origin, to_screen
from .decorators import require_focus
from .hotkey import is_stopped as _is_stopped
from .input import mouse_click_at as _mouse_click_at

# (x, y, width, height) in the active coord-mode space
Region = tuple[int, int, int, int]


def _get_window_screenshot() -> tuple[typing.Any, bool]:
    """capture the targeted game window; falls back to full-screen grab."""
    title, process_name = get_target()

    if title is not None or process_name is not None:
        hwnd = (
            options.target_window_handle
            or find_game_window(title=title, process_name=process_name)
        )
        if hwnd is not None:
            try:
                return capture_window(hwnd), True
            except Exception:
                pass

    if is_windows():
        from PIL import ImageGrab
        return ImageGrab.grab(all_screens=True), False
    else:
        import pyautogui
        return pyautogui.screenshot(), False


def _apply_region(
    image: typing.Any,
    region: Region | None,
    is_window_capture: bool,
) -> tuple[typing.Any, tuple[int, int]]:
    """crop image to region; returns cropped image and (offset_x, offset_y)."""
    if region is None:
        return image, (0, 0)

    rx, ry, rw, rh = region

    if is_window_capture:
        sx, sy = to_screen(rx, ry)
        wx, wy = get_window_origin()
        rx = sx - wx
        ry = sy - wy
    else:
        rx, ry = to_screen(rx, ry)

    cropped = image.crop((rx, ry, rx + rw, ry + rh))
    return cropped, (rx, ry)


@require_focus
def image_is_visible(
    image_path: str,
    confidence: float = 0.9,
    region: Region | None = None,
) -> bool:
    """return True if the reference image is visible in the game window."""
    image_path = resolve_asset_path(
        image_path, options.asset_base_mode, options.asset_base_dir
    )
    try:
        screen, is_win = _get_window_screenshot()
        haystack, _ = _apply_region(screen, region, is_win)
        pyscreeze.locate(needleImage=image_path, haystackImage=haystack, confidence=confidence)
        return True
    except pyscreeze.ImageNotFoundException:
        return False


@require_focus
def wait_for_image(
    image_path: str,
    confidence: float = 0.9,
    timeout: float | None = None,
    continue_after_timeout: bool = False,
    region: Region | None = None,
) -> bool:
    """block until the reference image appears; raises ImageTimeoutExpired on timeout."""
    image_path = resolve_asset_path(
        image_path, options.asset_base_mode, options.asset_base_dir
    )
    start = time.perf_counter()
    while not image_is_visible(image_path, confidence, region=region):
        if _is_stopped():
            return False
        if timeout is not None and time.perf_counter() - start >= timeout:
            if continue_after_timeout:
                return False
            raise ImageTimeoutExpired(
                f'Didn\'t find "{image_path}" after {timeout} seconds.'
            )
        wait(0.1)
    return True


@require_focus
def find_image_position(
    image_path: str,
    confidence: float = 0.9,
    region: Region | None = None,
) -> tuple[int, int, int, int] | None:
    """return (x, y, w, h) of the reference image in the active coord-mode space, or None."""
    image_path = resolve_asset_path(
        image_path, options.asset_base_mode, options.asset_base_dir
    )
    try:
        screen, is_win = _get_window_screenshot()
        haystack, (offset_x, offset_y) = _apply_region(screen, region, is_win)
        box = pyscreeze.locate(
            needleImage=image_path, haystackImage=haystack, confidence=confidence
        )
        if box is None:
            return None

        lx = box[0] + offset_x
        ly = box[1] + offset_y
        if is_win:
            wx, wy = get_window_origin()
            lx += wx
            ly += wy

        cx, cy = from_screen(lx, ly)
        return (cx, cy, box[2], box[3])
    except pyscreeze.ImageNotFoundException:
        return None


@require_focus
def click_image(
    image_path: str,
    confidence: float = 0.9,
    region: Region | None = None,
    button: str = "left",
    clicks: int = 1,
    duration: float = 0,
    click_hold_duration: float | None = None,
    click_interval: float | None = None,
) -> bool:
    """find the reference image and click its centre; return True if found."""
    image_path = resolve_asset_path(
        image_path, options.asset_base_mode, options.asset_base_dir
    )
    box = find_image_position(image_path, confidence, region=region)
    if box is None:
        return False
    cx = box[0] + box[2] // 2
    cy = box[1] + box[3] // 2
    _mouse_click_at(
        cx, cy,
        button=button,
        clicks=clicks,
        duration=duration,
        click_hold_duration=click_hold_duration,
        click_interval=click_interval,
    )
    return True


@require_focus
def find_all_image_positions(
    image_path: str,
    confidence: float = 0.9,
    region: Region | None = None,
) -> list[tuple[int, int, int, int]]:
    """return all occurrences of the reference image as (x, y, w, h) in the active coord-mode space."""
    image_path = resolve_asset_path(
        image_path, options.asset_base_mode, options.asset_base_dir
    )
    try:
        screen, is_win = _get_window_screenshot()
        haystack, (offset_x, offset_y) = _apply_region(screen, region, is_win)
        matches = list(pyscreeze.locateAll(
            needleImage=image_path, haystackImage=haystack, confidence=confidence
        ))
        wx, wy = get_window_origin() if is_win else (0, 0)
        result = []
        for box in matches:
            sx = box[0] + offset_x + wx
            sy = box[1] + offset_y + wy
            cx, cy = from_screen(sx, sy)
            result.append((cx, cy, box[2], box[3]))
        return result
    except Exception:
        return []


__all__ = [
    "image_is_visible",
    "wait_for_image",
    "find_image_position",
    "click_image",
    "find_all_image_positions",
]
