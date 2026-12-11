from zephyr_boardfarm.domain.usb import PortStatus, PowerState, UsbDevice, UsbError, UsbPort


class FakeUsbHub:
    """Hubs with the given ports, all powered, and what is plugged into each."""

    def __init__(self, ports: dict[UsbPort, UsbDevice | None]) -> None:
        self._ports: dict[UsbPort, UsbDevice | None] = ports
        self.switched: list[tuple[UsbPort, PowerState]] = []
        self.fail_on: PowerState | None = None

    def ports(self, hub: str) -> list[UsbPort]:
        return [port for port in self._ports if port.hub == hub]

    def status(self, port: UsbPort) -> PortStatus:
        return PortStatus(port, dict(self.switched).get(port, "on"), self._ports[port])

    def set_power(self, port: UsbPort, state: PowerState) -> None:
        self.switched.append((port, state))
        if state == self.fail_on:
            raise UsbError("refused")


class StubUsbPower:
    """Records the calls and returns canned statuses."""

    def __init__(self, statuses: list[PortStatus] | None = None, error: UsbError | None = None) -> None:
        self._statuses: list[PortStatus] = statuses or []
        self._error: UsbError | None = error
        self.calls: list[tuple[str, UsbPort]] = []

    def statuses(self, hub: str) -> list[PortStatus]:
        return self._statuses

    def on(self, port: UsbPort) -> None:
        self._record("on", port)

    def off(self, port: UsbPort) -> None:
        self._record("off", port)

    def cycle(self, port: UsbPort) -> None:
        self._record("cycle", port)

    def _record(self, action: str, port: UsbPort) -> None:
        if self._error is not None:
            raise self._error
        self.calls.append((action, port))
