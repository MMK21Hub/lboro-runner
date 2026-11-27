from importlib.metadata import PackageNotFoundError, version

from .game import main

try:
    package_name = __package__
except PackageNotFoundError:
    package_name = None

if package_name:
    __version__ = version(package_name)
else:
    # not running as an installed package
    __version__ = "0.0.0"

__all__ = ["__version__", "main"]
