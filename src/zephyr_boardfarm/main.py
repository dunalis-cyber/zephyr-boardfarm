"""Composition root and command-line entry point of zephyr-boardfarm."""

import argparse
from collections.abc import Sequence
from contextlib import suppress
from importlib.metadata import version
from pathlib import Path
from typing import Final

from zephyr_boardfarm.adapters.cli.usb import add_usb_arguments, run_usb
from zephyr_boardfarm.adapters.clock import SystemClock
from zephyr_boardfarm.adapters.http.boards import create_server
from zephyr_boardfarm.adapters.storage.sqlite import SqliteBoardStore
from zephyr_boardfarm.adapters.usb.sysfs import SysfsUsbHub
from zephyr_boardfarm.domain.board_inventory import BoardInventoryService
from zephyr_boardfarm.domain.usb import check_hub
from zephyr_boardfarm.domain.usb_power import UsbPowerService

DEFAULT_DB: Final[Path] = Path.home() / ".local" / "state" / "boardfarm" / "boards.db"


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
    serve_parser: argparse.ArgumentParser = commands.add_parser(
        "serve", help="serve the web UI and its API on this machine"
    )
    serve_parser.add_argument("hub", help="location of the hub boards are plugged into, e.g. 3-6")
    serve_parser.add_argument("--port", type=int, default=8080, help="TCP port (default: %(default)s)")
    serve_parser.add_argument(
        "--db", type=Path, default=DEFAULT_DB, help="database of names and tags (default: %(default)s)"
    )
    args: argparse.Namespace = parser.parse_args(argv)
    usb: UsbPowerService = UsbPowerService(SysfsUsbHub(), SystemClock())
    if args.command == "usb":
        return run_usb(args, usb)
    if args.command == "serve":
        try:
            check_hub(args.hub)
        except ValueError as exc:
            parser.error(str(exc))
        with create_server(BoardInventoryService(usb, SqliteBoardStore(args.db), args.hub), args.port) as server:
            print(f"Serving on http://{server.server_name}:{server.server_port}")
            with suppress(KeyboardInterrupt):
                server.serve_forever()
    return 0
