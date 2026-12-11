"""USB hub ports: where they are, what is plugged into them and whether they are powered."""

import re
from dataclasses import dataclass
from typing import Final, Literal

type PowerState = Literal["on", "off"]

HUB_PATTERN: Final[re.Pattern[str]] = re.compile(r"[0-9]+-[0-9]+(\.[0-9]+)*")


class UsbError(Exception):
    """A USB hub that cannot be read or switched."""


def check_hub(hub: str) -> None:
    """Reject anything but a kernel hub location, root hubs included.

    Args:
        hub: Location to check.

    Raises:
        ValueError: If the location is malformed.

    Example:
        >>> check_hub("3-6.3")
        >>> check_hub("usb3")
        Traceback (most recent call last):
        ValueError: invalid hub location 'usb3', expected e.g. '3-6.3'
    """
    if not HUB_PATTERN.fullmatch(hub):
        raise ValueError(f"invalid hub location {hub!r}, expected e.g. '3-6.3'")


@dataclass(frozen=True)
class UsbPort:
    """A physical port of a hub.

    Attributes:
        hub: Kernel location of the hub, e.g. ``3-6.3``.
        number: Port number on that hub, starting at 1.
    """

    hub: str
    number: int

    def __post_init__(self) -> None:
        """Reject malformed ports before they reach the hardware."""
        check_hub(self.hub)
        if self.number < 1:
            raise ValueError(f"port number must be >= 1, got {self.number}")


@dataclass(frozen=True)
class UsbDevice:
    """A device plugged into a port. Text fields are empty when the device does not provide them.

    Attributes:
        location: Kernel location of the device, e.g. ``3-6.3.2``.
        vendor_id: Vendor id, four hexadecimal digits.
        product_id: Product id, four hexadecimal digits.
        product: Product name.
        serial: Serial number, the probe id for a debug probe.
        is_hub: Whether the device is itself a hub, cascaded under the port.
        volume: Label of the disk the device exposes. On-board debug probes name their board there.
    """

    location: str
    vendor_id: str
    product_id: str
    product: str
    serial: str
    is_hub: bool = False
    volume: str = ""


@dataclass(frozen=True)
class PortStatus:
    """The state of a port at the time it was read.

    Attributes:
        port: The port.
        power: Whether the hub reports the port as powered.
        device: What is plugged into the port, None when nothing is detected.
    """

    port: UsbPort
    power: PowerState
    device: UsbDevice | None
