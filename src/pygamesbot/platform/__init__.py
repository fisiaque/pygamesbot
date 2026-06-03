"""Platform detection."""

import sys

PLATFORM = sys.platform


def is_windows() -> bool:
    return PLATFORM == "win32"


def is_mac() -> bool:
    return PLATFORM == "darwin"


def is_linux() -> bool:
    return PLATFORM == "linux"


def get_platform_name() -> str:
    if is_windows():
        return "windows"
    elif is_mac():
        return "mac"
    elif is_linux():
        return "linux"
    return f"unknown ({PLATFORM})"


def assert_supported() -> None:
    if not (is_windows() or is_mac() or is_linux()):
        raise RuntimeError(
            f"Unsupported platform: {PLATFORM}. "
            "pygamesbot supports Windows, macOS, and Linux."
        )


__all__ = ["is_windows", "is_mac", "is_linux", "get_platform_name", "assert_supported", "PLATFORM"]
