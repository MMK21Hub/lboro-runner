from importlib.metadata import PackageNotFoundError, version

from .game import main

if __package__:
    try:
        __version__ = version(__package__)
    except PackageNotFoundError:
        # not running as an installed package
        __version__ = "0.0.0"
else:
    __version__ = "0.0.0"

__all__ = ["__version__", "main"]
