"""shared utilities."""

import _thread
import sys
import time
from pathlib import Path
from types import TracebackType

import pyperclip

import __main__

from .bot.options import AssetBaseMode
from .platform import is_mac


def _paste_text(text: str) -> None:
    """copy text to clipboard and paste via the platform shortcut."""
    pyperclip.copy(text)
    if is_mac():
        from .platform.dispatcher import platform_key_down, platform_key_up
        platform_key_down("command")
        platform_key_down("v")
        platform_key_up("v")
        platform_key_up("command")
    else:
        from .platform.dispatcher import platform_key_down, platform_key_up
        platform_key_down("ctrl")
        platform_key_down("v")
        platform_key_up("v")
        platform_key_up("ctrl")


def resolve_asset_path(path: str, mode: AssetBaseMode, custom_dir: str | None = None) -> str:
    p = Path(path)

    if p.is_absolute():
        return str(p)

    if mode.name == "GLOBAL":
        return str(p)

    elif mode.name == "LOCAL":
        main_file = getattr(__main__, "__file__", None)
        if main_file:
            base = Path(main_file).resolve().parent
            return str(base / p)

    elif mode.name == "CUSTOM" and custom_dir:
        return str(Path(custom_dir) / p)

    return str(p)


def sleep(seconds: float) -> None:
    """interruptible sleep — returns early when a registered HotkeyManager signals stop."""
    from .core.hotkey import is_stopped  # noqa: PLC0415

    start = time.perf_counter()
    while time.perf_counter() - start < seconds:
        if is_stopped():
            return
        time.sleep(0.05)


def wait(seconds: float) -> None:
    """suspend execution; use instead of time.sleep to keep the failsafe hotkey responsive."""
    sleep(seconds)


def open_uri(uri: str) -> None:
    """open a uri or file path using the platform launcher."""
    import subprocess

    from .platform import is_linux, is_mac, is_windows

    if is_windows():
        subprocess.run(["cmd", "/c", "start", "", uri], check=False)
    elif is_mac():
        subprocess.run(["open", uri], check=False)
    elif is_linux():
        subprocess.run(["xdg-open", uri], check=False)
    else:
        raise RuntimeError("Unsupported platform for URI/file launching.")


def launch_executable(path: str, *args: str) -> None:
    """launch a local executable directly."""
    import subprocess
    subprocess.Popen([path, *args])


def parse_special_key_for_pynput(key: str) -> str:
    try:
        from pynput import keyboard as pynput_keyboard
        if hasattr(pynput_keyboard.Key, key):
            return f"<{key}>"
    except Exception:
        pass
    return key


_failsafe_hook_installed = False


def _install_failsafe_hook() -> None:
    global _failsafe_hook_installed
    if _failsafe_hook_installed:
        return
    _failsafe_hook_installed = True
    old_hook = sys.excepthook

    def failsafe_excepthook(
        exc_type: type[BaseException],
        exc: BaseException,
        tb: TracebackType | None,
    ) -> None:
        old_hook(exc_type, exc, tb)
        if exc_type is KeyboardInterrupt:
            from .bot.bot import keybinds
            print(
                f"\nFailsafe triggered ({keybinds._FAILSAFE_HOTKEY})\n"
                f"If unintentional, you may have pressed the hotkey by accident.\n"
                f"Change it with bot.keybinds.set_failsafe_hotkey(...).\n"
            )

    sys.excepthook = failsafe_excepthook


def _failsafe() -> None:
    _install_failsafe_hook()
    _thread.interrupt_main()


__all__ = ["wait", "open_uri", "launch_executable"]
