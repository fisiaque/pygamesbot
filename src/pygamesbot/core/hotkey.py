"""global hotkey manager — runs in a daemon thread via pynput.GlobalHotKeys."""

from __future__ import annotations

import builtins
import os
import threading
import time as _time_mod

_builtin_print = builtins.print

_POLL_INTERVAL = 0.05  # max latency between ] press and wake-up (seconds)

_active_manager: HotkeyManager | None = None


def register(manager: HotkeyManager) -> None:
    """register manager as the active stop-signal source."""
    global _active_manager
    _active_manager = manager


def is_stopped() -> bool:
    """return True when the registered manager has signalled stop."""
    return _active_manager is not None and not _active_manager.is_running()


class HotkeyManager:
    """listens for global hotkeys via pynput; [ = start, ] = stop, ctrl+q = quit."""

    def __init__(self) -> None:
        self._start_event = threading.Event()
        self._stop_event  = threading.Event()
        self._quit_event  = threading.Event()
        self._listener    = None

    def start_listening(self) -> None:
        """spawn the background GlobalHotKeys listener thread."""
        try:
            from pynput import keyboard as _kb

            def _on_start() -> None:
                self._stop_event.clear()
                self._start_event.set()

            def _on_stop() -> None:
                self._stop_event.set()

            def _on_quit() -> None:
                self._quit_event.set()
                self._stop_event.set()
                _builtin_print("\n[HotkeyManager] Ctrl+Q — force quit.")
                os._exit(0)

            listener = _kb.GlobalHotKeys({
                "[":        _on_start,
                "]":        _on_stop,
                "<ctrl>+q": _on_quit,
            })
            listener.daemon = True
            listener.start()
            self._listener = listener

        except Exception as exc:
            _builtin_print(f"[HotkeyManager] WARNING — could not start hotkey listener: {exc}")
            _builtin_print("[HotkeyManager] Hotkeys ([, ], Ctrl+Q) will not work.")

    def wait_for_start(self) -> None:
        """block until [ is pressed."""
        self._start_event.wait()
        self._start_event.clear()

    def wait(self, seconds: float) -> None:
        """interruptible sleep — returns immediately when ] is pressed."""
        deadline = _time_mod.monotonic() + seconds
        while _time_mod.monotonic() < deadline:
            remaining = deadline - _time_mod.monotonic()
            chunk = min(_POLL_INTERVAL, remaining)
            if self._stop_event.wait(timeout=chunk):
                return

    def is_running(self) -> bool:
        """return True while the macro should keep executing."""
        return not self._stop_event.is_set() and not self._quit_event.is_set()

    def reset(self) -> None:
        """clear stop state so the macro can be restarted with [."""
        self._stop_event.clear()


__all__ = ["HotkeyManager", "register", "is_stopped"]
