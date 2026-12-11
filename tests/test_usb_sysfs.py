from pathlib import Path

import pytest

from zephyr_boardfarm.adapters.usb.sysfs import SysfsUsbHub
from zephyr_boardfarm.domain.usb import UsbDevice, UsbError, UsbPort

# RSHTECH RSH-ST10C-6: one hub cascading two others, USB 2 side on bus 3 and USB 3 side on bus 4.
TWINS = {"3-6": "4-2", "3-6.3": "4-2.3", "3-6.3.4": "4-2.3.4"}


def port_dir(root: Path, hub: str, number: int) -> Path:
    return root / f"{hub}:1.0" / f"{hub}-port{number}"


def plug(root: Path, location: str, **attributes: str) -> None:
    (root / location).mkdir()
    for name, value in attributes.items():
        (root / location / name).write_text(f"{value}\n")
    hub, dot, number = location.rpartition(".")
    if dot:
        (port_dir(root, hub, int(number)) / "device").symlink_to(root / location)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    for hub, twin in TWINS.items():
        for number in range(1, 5):
            for side in (hub, twin):
                port_dir(tmp_path, side, number).mkdir(parents=True)
                (port_dir(tmp_path, side, number) / "disable").write_text("0\n")
            (port_dir(tmp_path, hub, number) / "peer").symlink_to(port_dir(tmp_path, twin, number))
        plug(tmp_path, hub, bDeviceClass="09", maxchild="4")
    return tmp_path


def test_ports_are_those_of_the_hub_itself(root: Path) -> None:
    assert SysfsUsbHub(root).ports("3-6") == [UsbPort("3-6", number) for number in (1, 2, 3, 4)]


def test_status_tells_a_cascaded_hub_from_a_board(root: Path) -> None:
    plug(root, "3-6.1", bDeviceClass="ef")
    hub = SysfsUsbHub(root)
    devices = [hub.status(UsbPort("3-6", number)).device for number in (1, 3)]
    assert [(device.location, device.is_hub) for device in devices if device] == [("3-6.1", False), ("3-6.3", True)]


def test_ports_of_a_missing_hub(root: Path) -> None:
    with pytest.raises(UsbError):
        SysfsUsbHub(root).ports("9-9")


def test_status_of_a_plugged_port(root: Path) -> None:
    plug(root, "3-6.3.2", bDeviceClass="ef", idVendor="0483", idProduct="374e", product="STLINK-V3", serial="42")
    status = SysfsUsbHub(root).status(UsbPort("3-6.3", 2))
    assert status.power == "on"
    assert status.device == UsbDevice("3-6.3.2", "0483", "374e", "STLINK-V3", "42")


def test_status_finds_a_device_on_the_usb3_side(root: Path) -> None:
    plug(root, "4-2.1", idVendor="0781")
    device = SysfsUsbHub(root).status(UsbPort("3-6", 1)).device
    assert device is not None
    assert device.location == "4-2.1"


def test_status_strips_control_characters(root: Path) -> None:
    plug(root, "3-6.1", product="\x1b[31mEVIL")
    device = SysfsUsbHub(root).status(UsbPort("3-6", 1)).device
    assert device is not None
    assert device.product == "[31mEVIL"


def test_set_power_switches_both_sides(root: Path) -> None:
    hub = SysfsUsbHub(root)
    port = UsbPort("3-6.3", 2)
    hub.set_power(port, "off")
    assert [(port_dir(root, side, 2) / "disable").read_text() for side in ("3-6.3", "4-2.3")] == ["1", "1"]
    assert hub.status(port).power == "off"
    hub.set_power(port, "on")
    assert hub.status(port).power == "on"


def test_port_is_powered_while_one_side_is(root: Path) -> None:
    (port_dir(root, "3-6", 1) / "disable").write_text("1")
    assert SysfsUsbHub(root).status(UsbPort("3-6", 1)).power == "on"


def test_hub_connected_in_usb2_has_no_twin(root: Path) -> None:
    (port_dir(root, "3-6", 1) / "peer").unlink()
    hub = SysfsUsbHub(root)
    hub.set_power(UsbPort("3-6", 1), "off")
    assert hub.status(UsbPort("3-6", 1)).power == "off"


def test_missing_port_is_an_error(root: Path) -> None:
    with pytest.raises(UsbError):
        SysfsUsbHub(root).set_power(UsbPort("3-6", 9), "on")
    with pytest.raises(UsbError):
        SysfsUsbHub(root).status(UsbPort("3-6", 9))


def test_status_reads_the_disk_label_from_udev(root: Path) -> None:
    plug(root, "3-6.1", serial="42")
    disk = root / "3-6.1" / "3-6.1:1.1" / "host0" / "target0:0:0" / "0:0:0:0" / "block" / "sda"
    disk.mkdir(parents=True)
    (disk / "dev").write_text("8:0\n")
    udev = root / "udev"
    hub = SysfsUsbHub(root, udev)
    port = UsbPort("3-6", 1)
    device = hub.status(port).device
    assert device is not None
    assert device.volume == ""  # plugged in, not yet processed by udev
    udev.mkdir()
    (udev / "b8:0").write_text("S:disk/by-label/DIS_H573II\nE:ID_VENDOR=MBED\nE:ID_FS_LABEL=DIS_H573II\n")
    device = hub.status(port).device
    assert device is not None
    assert device.volume == "DIS_H573II"
