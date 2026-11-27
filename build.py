#!/usr/bin/env python3
"""Freeze the game into a distributable bundle for judges / itch.io.

Usage:
    uv run --with pyinstaller python build.py
    uv run --with pyinstaller python build.py --onefile
    uv run --with pyinstaller python build.py --zip

The game name and package are read from pyproject.toml, so renaming happens in
one place. The result lands in dist/. Build on the OS you are shipping to:
PyInstaller cannot cross-compile, so the Windows .exe must be built on Windows.
"""

from __future__ import annotations

import argparse
import platform
import shutil
import subprocess
import sys
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
WORK = ROOT / "build"


class Project:
    """The handful of names build.py needs, all derived from pyproject.toml."""

    def __init__(self, root: Path) -> None:
        pyproject = root / "pyproject.toml"
        if not pyproject.is_file():
            fail(f"pyproject.toml not found in {root}")

        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        project = data["project"]

        # Distribution name, e.g. "lboro-runner" -- used for the exe/zip name.
        self.name: str = project["name"]

        # Package directory, derived from the console-script target
        # "lboro_runner:main" -> "lboro_runner".
        scripts = project.get("scripts") or {}
        if not scripts:
            fail("no [project.scripts] entry to derive the package from")
        target = next(iter(scripts.values()))
        self.package: str = target.split(":")[0].split(".")[0]

        self.entry: Path = SRC / self.package / "__main__.py"


def main() -> int:
    args = parse_args()
    proj = Project(ROOT)

    if not proj.entry.is_file():
        fail(f"entry point not found: {proj.entry}")

    try:
        import PyInstaller  # noqa: F401
    except ModuleNotFoundError:
        fail(
            "PyInstaller is not installed.\n"
            "Run:  uv run --with pyinstaller python build.py"
        )

    if args.clean:
        for path in (WORK, DIST / proj.name):
            if path.exists():
                print(f"removing {path.relative_to(ROOT)}")
                shutil.rmtree(path)

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--console",
        "--name",
        proj.name,
        "--paths",
        str(SRC),
        # jinxed resolves its terminfo backend at runtime via
        # importlib.import_module("jinxed.terminfo.%s" % $TERM). Static
        # analysis cannot see these, so without this the exe dies on launch
        # with "Could not find terminal xterm-256color".
        "--collect-submodules=jinxed",
        # blessed swaps in blessed.win_terminal on Windows and lazily exposes
        # capabilities through __getattr__; collect the whole package.
        "--collect-submodules=blessed",
        # Exclude heavy bits the game never touches.
        # NOTE: do not exclude unittest -- jinxed does
        # `from unittest import mock` at import time.
        "--exclude-module=tkinter",
        "--exclude-module=pydoc",
        str(proj.entry),
    ]
    if args.onefile:
        cmd.insert(-1, "--onefile")

    print(f"\n{'=' * 70}")
    print(f"Building {proj.name} for {platform.system()} ({platform.machine()})")
    print(f"Mode: {'onefile' if args.onefile else 'onedir'}")
    print(f"{'=' * 70}\n")

    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        fail("PyInstaller failed")

    artifact = DIST / (f"{proj.name}.exe" if args.onefile else proj.name)
    if not artifact.exists():
        artifact = DIST / proj.name
    if not artifact.exists():
        fail(f"expected artifact missing at {artifact}")

    if args.zip:
        archive = DIST / f"{proj.name}-{platform.system().lower()}-{platform.machine()}.zip"
        print(f"\nwriting {archive.relative_to(ROOT)}")
        write_zip(archive, artifact, args.onefile)
        report(archive)
    else:
        report(artifact)

    return 0


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument(
        "--onefile",
        action="store_true",
        help="single exe that self-extracts to a temp dir (slower start, more AV false positives)",
    )
    p.add_argument("--zip", action="store_true", help="also produce a zip ready to upload to itch.io")
    p.add_argument("--clean", action="store_true", help="remove previous build/ and dist/<name> first")
    return p.parse_args()


def write_zip(archive: Path, artifact: Path, onefile: bool) -> None:
    root = archive.with_suffix("").name
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        if onefile:
            zf.write(artifact, f"{root}/{artifact.name}")
            return
        for path in sorted(artifact.rglob("*")):
            if path.is_file():
                zf.write(path, f"{root}/{path.relative_to(artifact)}")


def report(artifact: Path) -> None:
    if artifact.is_dir():
        size = sum(f.stat().st_size for f in artifact.rglob("*") if f.is_file())
    else:
        size = artifact.stat().st_size
    print(f"\n✓ built {artifact.relative_to(ROOT)} ({size / 1024 / 1024:.1f} MB)")


def fail(message: str) -> None:
    print(f"\nerror: {message}", file=sys.stderr)
    raise SystemExit(1)


if __name__ == "__main__":
    raise SystemExit(main())
