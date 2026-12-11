"""Use cases on the USB ports boards are plugged into."""

from typing import TYPE_CHECKING, Final, override

from zephyr_boardfarm.domain.usb import PortStatus, UsbDevice, UsbError, UsbPort, check_hub
from zephyr_boardfarm.ports.usb import UsbHub, UsbPower

if TYPE_CHECKING:
    from zephyr_boardfarm.ports.clock import Clock

OFF_TIME_S: Final[float] = 1.0


class UsbPowerService(UsbPower):
    """``UsbPower`` on top of any ``UsbHub``."""

    def __init__(self, hub: UsbHub, clock: "Clock") -> None:
        """Create the service.

        Args:
            hub: Access to the hubs.
            clock: Used to wait while a port is off.
        """
        self._hub: UsbHub = hub
        self._clock: Clock = clock

    @override
    def statuses(self, hub: str) -> list[PortStatus]:
        check_hub(hub)
        found: list[PortStatus] = []
        for port in self._hub.ports(hub):
            status: PortStatus = self._hub.status(port)
            if status.device is not None and status.device.is_hub:
                found += self.statuses(status.device.location)
            else:
                found.append(status)
        return found

    @override
    def on(self, port: UsbPort) -> None:
        self._hub.set_power(port, "on")

    @override
    def off(self, port: UsbPort) -> None:
        self._check_not_hub(port)
        self._hub.set_power(port, "off")

    @override
    def cycle(self, port: UsbPort) -> None:
        self._check_not_hub(port)
        try:
            self._hub.set_power(port, "off")
            self._clock.sleep(OFF_TIME_S)
        finally:
            self._hub.set_power(port, "on")

    def _check_not_hub(self, port: UsbPort) -> None:
        """Refuse a port leading to a cascaded hub: switching it off would drop every board below."""
        device: UsbDevice | None = self._hub.status(port).device
        if device is not None and device.is_hub:
            raise UsbError(f"hub {port.hub} port {port.number} leads to another hub")
