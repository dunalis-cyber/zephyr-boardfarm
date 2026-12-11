"""USB ports of the hexagon: what the domain needs from a hub, and what it offers on top of it."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from zephyr_boardfarm.domain.usb import PortStatus, PowerState, UsbPort


class UsbHub(Protocol):
    """Reads and switches the ports of the USB hubs of this host."""

    def ports(self, hub: str) -> "list[UsbPort]":
        """List the ports of a hub itself, including those leading to a cascaded hub.

        Args:
            hub: Kernel location of the hub, already validated.

        Raises:
            UsbError: If there is no such hub.
        """
        ...

    def status(self, port: "UsbPort") -> "PortStatus":
        """Read the power state of a port and what is plugged into it.

        Args:
            port: Port to read.

        Raises:
            UsbError: If the port cannot be read.
        """
        ...

    def set_power(self, port: "UsbPort", state: "PowerState") -> None:
        """Switch the power of a port. Idempotent.

        Args:
            port: Port to switch.
            state: Wanted state.

        Raises:
            UsbError: If the port cannot be switched. It may be left partly switched.
        """
        ...


class UsbPower(Protocol):
    """Shows and controls the power of the ports boards are plugged into."""

    def statuses(self, hub: str) -> "list[PortStatus]":
        """Read every port of a hub and of the hubs cascaded under it.

        Ports leading to a cascaded hub are replaced by the ports of that hub.

        Args:
            hub: Kernel location of the hub.

        Raises:
            UsbError: If the hub cannot be read.
            ValueError: If the location is malformed.
        """
        ...

    def on(self, port: "UsbPort") -> None:
        """Power a port on.

        Args:
            port: Port to switch.

        Raises:
            UsbError: If the port cannot be switched.
        """
        ...

    def off(self, port: "UsbPort") -> None:
        """Power a port off.

        Args:
            port: Port to switch.

        Raises:
            UsbError: If the port cannot be switched, or leads to a cascaded hub.
        """
        ...

    def cycle(self, port: "UsbPort") -> None:
        """Power a port off then on again, even when interrupted in between.

        Returns once power is back, without waiting for the device to enumerate.

        Args:
            port: Port to switch.

        Raises:
            UsbError: If the port cannot be switched, or leads to a cascaded hub.
        """
        ...
