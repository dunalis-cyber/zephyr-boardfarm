"""The ``boardfarm usb`` commands."""

import sys
from typing import TYPE_CHECKING

from zephyr_boardfarm.domain.usb import PortStatus, UsbError, UsbPort

if TYPE_CHECKING:
    import argparse

    from zephyr_boardfarm.ports.usb import UsbPower


def add_usb_arguments(parser: "argparse.ArgumentParser") -> None:
    """Declare the ``usb`` commands.

    Args:
        parser: Parser of ``boardfarm usb``, modified in place.
    """
    actions = parser.add_subparsers(dest="action", required=True)
    list_parser: argparse.ArgumentParser = actions.add_parser("list", help="show the ports of a hub")
    list_parser.add_argument("hub", help="hub location, e.g. 3-6")
    for action, summary in (
        ("on", "power a port on"),
        ("off", "power a port off"),
        ("cycle", "power a port off then on"),
    ):
        action_parser: argparse.ArgumentParser = actions.add_parser(action, help=summary)
        action_parser.add_argument("hub", help="hub location as shown by list, e.g. 3-6.3")
        action_parser.add_argument("port", type=int, help="port number on that hub")


def run_usb(args: "argparse.Namespace", usb: "UsbPower") -> int:
    """Run a ``usb`` command.

    Args:
        args: Arguments declared by ``add_usb_arguments``, parsed.
        usb: Service the command acts on.

    Returns:
        The process exit code.
    """
    try:
        match args.action:
            case "list":
                for status in usb.statuses(args.hub):
                    print(_format(status))
            case "on":
                usb.on(UsbPort(args.hub, args.port))
            case "off":
                usb.off(UsbPort(args.hub, args.port))
            case "cycle":
                usb.cycle(UsbPort(args.hub, args.port))
    except (UsbError, ValueError) as exc:
        print(f"boardfarm: {exc}", file=sys.stderr)
        return 1
    return 0


def _format(status: PortStatus) -> str:
    device: str = "-"
    if status.device is not None:
        device = f"{status.device.vendor_id}:{status.device.product_id} {status.device.product} {status.device.serial}"
    return f"{status.port.hub:<10} {status.port.number:>2}  {status.power:<3}  {device}".rstrip()
