"""Composition root and command-line entry point of zephyr-boardfarm."""

import argparse
from collections.abc import Sequence
from importlib.metadata import version

from zephyr_boardfarm.adapters.cli.usb import add_usb_arguments, run_usb
from zephyr_boardfarm.adapters.clock import SystemClock
from zephyr_boardfarm.adapters.usb.sysfs import SysfsUsbHub
from zephyr_boardfarm.domain.usb_power import UsbPowerService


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
    commands = parser.add_subparsers(dest="command")
    add_usb_arguments(commands.add_parser("usb", help="show and switch USB hub ports"))
    args: argparse.Namespace = parser.parse_args(argv)
    if args.command == "usb":
        return run_usb(args, UsbPowerService(SysfsUsbHub(), SystemClock()))
    return 0
