"""basic smoke tests — no game window required."""

import sys
import pytest


def test_import():
    import pygamesbot  # noqa: F401


def test_platform_detection():
    from pygamesbot.platform import is_windows, is_mac, is_linux, get_platform_name

    platforms = [is_windows(), is_mac(), is_linux()]
    assert sum(platforms) == 1

    name = get_platform_name()
    assert name in {"windows", "mac", "linux"}


def test_exceptions_importable():
    from pygamesbot.exceptions import (  # noqa: F401
        NoGameWindowException,
        ImageTimeoutExpired,
        GameLaunchException,
    )


def test_constants_importable():
    from pygamesbot.constants import WALK_DIRECTIONS, UI_ACTIONS, KEYBOARD_KEYS  # noqa: F401


@pytest.mark.skipif(sys.platform != "win32", reason="Windows-only")
def test_windows_backend_importable():
    from pygamesbot.platform.window_windows import find_game_window  # noqa: F401


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS-only")
def test_mac_backend_importable():
    from pygamesbot.platform.window_mac import find_game_window  # noqa: F401


@pytest.mark.skipif(sys.platform != "linux", reason="Linux-only")
def test_linux_backend_importable():
    from pygamesbot.platform.window_linux import find_game_window  # noqa: F401


class TestParseColor:
    """unit tests for _parse_color."""

    def _parse(self, color):
        from pygamesbot.core.pixel import _parse_color
        return _parse_color(color)

    def test_rgb_tuple(self):
        assert self._parse((255, 128, 0)) == (255, 128, 0)

    def test_rgb_tuple_black(self):
        assert self._parse((0, 0, 0)) == (0, 0, 0)

    def test_packed_int(self):
        assert self._parse(0xFF8000) == (255, 128, 0)

    def test_packed_int_zero(self):
        assert self._parse(0x000000) == (0, 0, 0)

    def test_packed_int_white(self):
        assert self._parse(0xFFFFFF) == (255, 255, 255)

    def test_hex_string_hash(self):
        assert self._parse("#FF8000") == (255, 128, 0)

    def test_hex_string_no_hash(self):
        assert self._parse("FF8000") == (255, 128, 0)

    def test_hex_string_lowercase(self):
        assert self._parse("#ff8000") == (255, 128, 0)

    def test_invalid_tuple_length(self):
        with pytest.raises(ValueError):
            self._parse((255, 0))

    def test_invalid_hex_string(self):
        with pytest.raises(ValueError):
            self._parse("#FFF")

    def test_invalid_type(self):
        with pytest.raises(TypeError):
            self._parse(3.14)


class TestColorHelpers:
    """unit tests for color_to_hex and color_to_int."""

    def test_color_to_hex_from_tuple(self):
        from pygamesbot.core.pixel import color_to_hex
        assert color_to_hex((255, 128, 0)) == "#FF8000"

    def test_color_to_hex_from_int(self):
        from pygamesbot.core.pixel import color_to_hex
        assert color_to_hex(0xFF8000) == "#FF8000"

    def test_color_to_hex_black(self):
        from pygamesbot.core.pixel import color_to_hex
        assert color_to_hex((0, 0, 0)) == "#000000"

    def test_color_to_int_from_tuple(self):
        from pygamesbot.core.pixel import color_to_int
        assert color_to_int((255, 0, 0)) == 0xFF0000

    def test_color_to_int_from_hex_string(self):
        from pygamesbot.core.pixel import color_to_int
        assert color_to_int("#00FF00") == 0x00FF00

    def test_roundtrip_hex_to_int(self):
        from pygamesbot.core.pixel import color_to_hex, color_to_int
        original = "#1A2B3C"
        packed = color_to_int(original)
        back = color_to_hex(packed)
        assert back == original


class TestMatchMask:
    """unit tests for the numpy pixel-matching kernel."""

    def _mask(self, arr, r, g, b, var):
        from pygamesbot.core.pixel import _match_mask
        import numpy as np
        return _match_mask(np.array(arr, dtype=np.uint8), r, g, b, var)

    def test_exact_match_single_pixel(self):
        import numpy as np
        arr = np.array([[[255, 0, 0]]], dtype=np.uint8)
        mask = self._mask(arr, 255, 0, 0, 0)
        assert mask[0, 0] is np.bool_(True)

    def test_no_match_single_pixel(self):
        import numpy as np
        arr = np.array([[[0, 255, 0]]], dtype=np.uint8)
        mask = self._mask(arr, 255, 0, 0, 0)
        assert not mask[0, 0]

    def test_shade_variation_within_range(self):
        import numpy as np
        arr = np.array([[[245, 5, 5]]], dtype=np.uint8)
        mask = self._mask(arr, 255, 0, 0, 10)
        assert mask[0, 0]

    def test_shade_variation_just_outside_range(self):
        import numpy as np
        arr = np.array([[[244, 0, 0]]], dtype=np.uint8)
        mask = self._mask(arr, 255, 0, 0, 10)
        assert not mask[0, 0]

    def test_multi_pixel_partial_match(self):
        import numpy as np
        arr = np.array([[[255, 0, 0], [0, 255, 0], [250, 5, 5]]], dtype=np.uint8)
        mask = self._mask(arr, 255, 0, 0, 10)
        assert mask[0, 0]
        assert not mask[0, 1]
        assert mask[0, 2]


class TestPixelSearchAPI:
    """verify pixel functions are exported from the public api."""

    def test_pixel_functions_exported_from_core(self):
        from pygamesbot.core import pixel_get_color, pixel_is_visible, pixel_search, pixel_search_all  # noqa: F401

    def test_pixel_functions_exported_from_top_level(self):
        import pygamesbot as bot
        assert hasattr(bot, "pixel_get_color")
        assert hasattr(bot, "pixel_is_visible")
        assert hasattr(bot, "pixel_search")
        assert hasattr(bot, "pixel_search_all")
        assert hasattr(bot, "color_to_hex")
        assert hasattr(bot, "color_to_int")

    def test_color_input_type_exported(self):
        import pygamesbot as bot
        assert hasattr(bot, "ColorInput")

    def test_pixel_in_dunder_all(self):
        import pygamesbot as bot
        for name in ("pixel_get_color", "pixel_is_visible", "pixel_search",
                     "pixel_search_all", "color_to_hex", "color_to_int"):
            assert name in bot.__all__, f"{name!r} missing from pygamesbot.__all__"


class TestPixelIsVisible:
    """unit tests for pixel_is_visible using _match_mask directly."""

    def test_returns_true_when_match_found(self):
        from pygamesbot.core.pixel import _match_mask, _parse_color
        import numpy as np
        arr = np.array([[[0, 255, 0], [0, 0, 255], [255, 0, 0]]], dtype=np.uint8)
        r, g, b = _parse_color((255, 0, 0))
        mask = _match_mask(arr, r, g, b, 0)
        assert mask.any()

    def test_returns_false_when_no_match(self):
        from pygamesbot.core.pixel import _match_mask, _parse_color
        import numpy as np
        arr = np.array([[[0, 255, 0], [0, 0, 255]]], dtype=np.uint8)
        r, g, b = _parse_color((255, 0, 0))
        mask = _match_mask(arr, r, g, b, 0)
        assert not mask.any()

    def test_shade_variation_makes_visible(self):
        from pygamesbot.core.pixel import _match_mask
        import numpy as np
        arr = np.array([[[245, 5, 5]]], dtype=np.uint8)
        assert not _match_mask(arr, 255, 0, 0, 0).any()
        assert _match_mask(arr, 255, 0, 0, 10).any()

    def test_all_color_formats_accepted(self):
        from pygamesbot.core.pixel import _parse_color
        t = _parse_color((255, 128, 0))
        i = _parse_color(0xFF8000)
        s = _parse_color("#FF8000")
        assert t == i == s
