class NoGameWindowException(Exception):
    """Raised when the target game window cannot be found."""
    pass


class ImageTimeoutExpired(Exception):
    """Raised when waiting for an image times out."""
    pass


class GameLaunchException(Exception):
    """Raised when a game fails to launch."""
    pass


__all__ = [
    "NoGameWindowException",
    "ImageTimeoutExpired",
    "GameLaunchException",
]
