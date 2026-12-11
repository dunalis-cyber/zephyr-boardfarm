"""USB hubs through Linux sysfs.

The kernel exposes each hub port as ``<hub>:1.0/<hub>-port<N>``, whose ``disable`` attribute switches
its power. Writing to it needs the udev rule shipped in ``udev/``.

A USB 3 hub is two logical hubs, one per speed, sharing the same physical ports. The ``peer`` link of a
port leads to its twin. Power only drops once both are off, and a device shows up on either of them.

The label of the disk a device exposes comes from the udev database: nothing is mounted.
"""

from pathlib import Path
from typing import Final, override

from zephyr_boardfarm.domain.usb import PortStatus, PowerState, UsbDevice, UsbError, UsbPort
from zephyr_boardfarm.ports.usb import UsbHub

SYSFS_ROOT: Final[Path] = Path("/sys/bus/usb/devices")
UDEV_DATA: Final[Path] = Path("/run/udev/data")
HUB_CLASS: Final[str] = "09"


class SysfsUsbHub(UsbHub):
    """``UsbHub`` backed by sysfs. Requires a hub with per-port power switching (PPPS)."""

    def __init__(self, root: Path = SYSFS_ROOT, udev_data: Path = UDEV_DATA) -> None:
        """Create the adapter.

        Args:
            root: Directory listing the USB devices.
            udev_data: Directory of the udev database.
        """
        self._root: Path = root
        self._udev_data: Path = udev_data

    @override
    def ports(self, hub: str) -> list[UsbPort]:
        try:
            count: int = int((self._root / hub / "maxchild").read_text())
        except (OSError, ValueError) as exc:
            raise UsbError(f"no USB hub at {hub}") from exc
        return [UsbPort(hub, number) for number in range(1, count + 1)]

    @override
    def status(self, port: UsbPort) -> PortStatus:
        sides: list[Path] = self._sides(port)
        try:
            powered: bool = any((side / "disable").read_text().strip() == "0" for side in sides)
        except OSError as exc:
            raise UsbError(f"cannot read hub {port.hub} port {port.number}: {exc.strerror}") from exc
        device: UsbDevice | None = next(
            (self._device(side / "device") for side in sides if (side / "device").exists()), None
        )
        return PortStatus(port, "on" if powered else "off", device)

    @override
    def set_power(self, port: UsbPort, state: PowerState) -> None:
        for side in self._sides(port):
            try:
                (side / "disable").write_text("0" if state == "on" else "1")
            except OSError as exc:
                raise UsbError(f"cannot switch hub {port.hub} port {port.number} {state}: {exc.strerror}") from exc

    def _sides(self, port: UsbPort) -> list[Path]:
        """Return the port directory, followed by its twin's on a hub connected in USB 3."""
        side: Path = self._root / f"{port.hub}:1.0" / f"{port.hub}-port{port.number}"
        peer: Path = side / "peer"
        return [side, peer] if peer.exists() else [side]

    def _device(self, link: Path) -> UsbDevice:
        device: Path = link.resolve()
        return UsbDevice(
            location=device.name,
            vendor_id=_read(device, "idVendor"),
            product_id=_read(device, "idProduct"),
            product=_read(device, "product"),
            serial=_read(device, "serial"),
            is_hub=_read(device, "bDeviceClass") == HUB_CLASS,
            volume=self._volume(device),
        )

    def _volume(self, device: Path) -> str:
        """Return the label of the first labelled disk of a device, empty when there is none."""
        for number in sorted(device.glob("*:*/host*/target*/*/block/*/dev")):
            entry: Path = self._udev_data / f"b{_read(number.parent, number.name)}"
            try:
                lines: list[str] = entry.read_text(errors="replace").splitlines()
            except OSError:
                continue
            for line in lines:
                if line.startswith("E:ID_FS_LABEL="):
                    return _printable(line.partition("=")[2])
        return ""


def _read(device: Path, attribute: str) -> str:
    """Return an attribute, empty when missing.

    The text comes from the device itself: control characters are dropped before they reach a terminal.
    """
    try:
        text: str = (device / attribute).read_text(errors="replace")
    except OSError:
        return ""
    return _printable(text)


def _printable(text: str) -> str:
    return "".join(char for char in text if char.isprintable()).strip()
