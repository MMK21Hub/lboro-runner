from importlib.metadata import version

from .game import main

if __package__:
    __version__ = version(__package__)
else:
    # not running as an installed package
    __version__ = "0.0.0"

__all__ = ["__version__", "main"]
