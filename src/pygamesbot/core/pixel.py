"""screen pixel colour inspection — ahk-style PixelGetColor / PixelSearch."""

from __future__ import annotations

import numpy as np
from PIL import Image

from .coords import from_screen, get_window_origin
from .decorators import require_focus
from .image import _apply_region, _get_window_screenshot

# (x, y, width, height) in the active coord-mode space
Region = tuple[int, int, int, int]

# accepted color input formats
ColorInput = tuple[int, int, int] | int | str


def _parse_color(color: ColorInput) -> tuple[int, int, int]:
    """normalise any accepted color format to an (r, g, b) tuple."""
    if isinstance(color, tuple):
        if len(color) != 3:
            raise ValueError(f"Color tuple must have 3 elements (R, G, B), got {len(color)}.")
        return int(color[0]), int(color[1]), int(color[2])

    if isinstance(color, int):
        r = (color >> 16) & 0xFF
        g = (color >> 8) & 0xFF
        b = color & 0xFF
        return r, g, b

    if isinstance(color, str):
        s = color.lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Color string must be '#RRGGBB' or 'RRGGBB', got {color!r}.")
        r = int(s[0:2], 16)
        g = int(s[2:4], 16)
        b = int(s[4:6], 16)
        return r, g, b

    raise TypeError(f"Unsupported color type: {type(color).__name__!r}.")


def _image_to_rgb_array(image: Image.Image) -> np.ndarray:
    """convert a PIL image to a uint8 RGB numpy array of shape (H, W, 3)."""
    if image.mode != "RGB":
        image = image.convert("RGB")
    return np.asarray(image, dtype=np.uint8)


def _match_mask(
    arr: np.ndarray,
    r: int,
    g: int,
    b: int,
    shade_variation: int,
) -> np.ndarray:
    """return a boolean mask where pixels are within shade_variation of (r, g, b)."""
    arr_i = arr.astype(np.int16)
    mask = (
        (np.abs(arr_i[:, :, 0] - r) <= shade_variation)
        & (np.abs(arr_i[:, :, 1] - g) <= shade_variation)
        & (np.abs(arr_i[:, :, 2] - b) <= shade_variation)
    )
    return mask


def _pixel_to_coordmode(
    col: int,
    row: int,
    offset_x: int,
    offset_y: int,
    is_window_capture: bool,
) -> tuple[int, int]:
    """convert a pixel position from the cropped screenshot to the active coord-mode space."""
    sx = col + offset_x
    sy = row + offset_y
    if is_window_capture:
        wx, wy = get_window_origin()
        sx += wx
        sy += wy
    return from_screen(sx, sy)


@require_focus
def pixel_get_color(x: int, y: int) -> tuple[int, int, int]:
    """return the rgb colour of a single pixel at (x, y) in the active coord-mode space."""
    from .coords import to_screen

    screen, is_win = _get_window_screenshot()
    arr = _image_to_rgb_array(screen)

    sx, sy = to_screen(x, y)
    if is_win:
        wx, wy = get_window_origin()
        px = sx - wx
        py = sy - wy
    else:
        px, py = sx, sy

    h, w = arr.shape[:2]
    if not (0 <= py < h and 0 <= px < w):
        raise ValueError(
            f"Pixel ({x}, {y}) is outside the captured area "
            f"(image size {w}×{h} in current coord mode)."
        )

    r, g, b = int(arr[py, px, 0]), int(arr[py, px, 1]), int(arr[py, px, 2])
    return r, g, b


@require_focus
def pixel_search(
    color: ColorInput,
    region: Region | None = None,
    shade_variation: int = 0,
) -> tuple[int, int] | None:
    """find the first pixel matching color; return (x, y) in active coord-mode space or None."""
    r, g, b = _parse_color(color)
    screen, is_win = _get_window_screenshot()
    haystack, (offset_x, offset_y) = _apply_region(screen, region, is_win)
    arr = _image_to_rgb_array(haystack)

    mask = _match_mask(arr, r, g, b, shade_variation)
    hits = np.argwhere(mask)

    if len(hits) == 0:
        return None

    row, col = int(hits[0, 0]), int(hits[0, 1])
    return _pixel_to_coordmode(col, row, offset_x, offset_y, is_win)


@require_focus
def pixel_is_visible(
    color: ColorInput,
    region: Region | None = None,
    shade_variation: int = 0,
) -> bool:
    """return True if any pixel matching color is visible in the game window."""
    return pixel_search(color, region=region, shade_variation=shade_variation) is not None


@require_focus
def pixel_search_all(
    color: ColorInput,
    region: Region | None = None,
    shade_variation: int = 0,
) -> list[tuple[int, int]]:
    """return all pixels matching color as (x, y) tuples in the active coord-mode space."""
    r, g, b = _parse_color(color)
    screen, is_win = _get_window_screenshot()
    haystack, (offset_x, offset_y) = _apply_region(screen, region, is_win)
    arr = _image_to_rgb_array(haystack)

    mask = _match_mask(arr, r, g, b, shade_variation)
    hits = np.argwhere(mask)

    result: list[tuple[int, int]] = []
    for hit in hits:
        row, col = int(hit[0]), int(hit[1])
        result.append(_pixel_to_coordmode(col, row, offset_x, offset_y, is_win))
    return result


def color_to_hex(color: ColorInput) -> str:
    """convert any accepted color format to a '#RRGGBB' hex string."""
    r, g, b = _parse_color(color)
    return f"#{r:02X}{g:02X}{b:02X}"


def color_to_int(color: ColorInput) -> int:
    """convert any accepted color format to a packed 0xRRGGBB integer."""
    r, g, b = _parse_color(color)
    return (r << 16) | (g << 8) | b


__all__ = [
    "pixel_get_color",
    "pixel_is_visible",
    "pixel_search",
    "pixel_search_all",
    "color_to_hex",
    "color_to_int",
]
