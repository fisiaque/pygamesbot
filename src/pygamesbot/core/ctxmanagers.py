"""context managers for pygamesbot."""

from ..platform.dispatcher import get_current_focused_window, restore_window_focus


class restore_focus:
    """context manager that restores focus to the previously active window on exit."""

    def __enter__(self):
        self._previous_window = get_current_focused_window()

    def __exit__(self, exc_type, exc_value, exc_traceback):
        if self._previous_window:
            restore_window_focus(self._previous_window)


__all__ = ["restore_focus"]
