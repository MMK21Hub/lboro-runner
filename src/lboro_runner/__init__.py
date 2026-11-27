from importlib.metadata import PackageNotFoundError, version

from lboro_runner.game import main

try:
    __version__ = version("lboro-runner")
except PackageNotFoundError:  # running from a source tree, not an installed wheel
    __version__ = "0.0.0"

__all__ = ["__version__", "main"]
