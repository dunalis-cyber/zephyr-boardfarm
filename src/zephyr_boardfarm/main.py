"""Composition root and command-line entry point of zephyr-boardfarm."""

import argparse
from collections.abc import Sequence
from importlib.metadata import version


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ``boardfarm`` command line.

    Args:
        argv: Arguments without the program name. Defaults to ``sys.argv[1:]``.

    Returns:
        The process exit code.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="boardfarm",
        description="A lightweight board farm for Zephyr RTOS hardware.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {version('zephyr-boardfarm')}")
    parser.parse_args(argv)
    return 0
