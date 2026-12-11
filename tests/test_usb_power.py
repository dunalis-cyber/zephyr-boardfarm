import pytest

from tests.fakes.clock import FakeClock
from tests.fakes.usb import FakeUsbHub
from zephyr_boardfarm.domain.usb import UsbDevice, UsbError, UsbPort
from zephyr_boardfarm.domain.usb_power import OFF_TIME_S, UsbPowerService

PORT = UsbPort("3-6.3", 2)
CASCADE = UsbPort("3-6", 3)
CASCADED_HUB = UsbDevice("3-6.3", "0bda", "5411", "USB2.1 Hub", "", is_hub=True)


@pytest.mark.parametrize(("hub", "number"), [("abc", 1), ("usb3", 1), ("3-6\n", 1), ("../etc", 1), ("3-6", 0)])
def test_malformed_port_is_rejected(hub: str, number: int) -> None:
    with pytest.raises(ValueError):
        UsbPort(hub, number)


def test_statuses_cover_cascaded_hubs() -> None:
    first, last = UsbPort("3-6", 1), UsbPort("3-6", 4)
    hub = FakeUsbHub({first: None, CASCADE: CASCADED_HUB, last: None, PORT: None})
    service = UsbPowerService(hub, FakeClock())
    service.off(PORT)
    statuses = [(status.port, status.power) for status in service.statuses("3-6")]
    assert statuses == [(first, "on"), (PORT, "off"), (last, "on")]


def test_statuses_reject_malformed_hub() -> None:
    with pytest.raises(ValueError):
        UsbPowerService(FakeUsbHub({}), FakeClock()).statuses("../etc")


def test_cycle_waits_between_off_and_on() -> None:
    hub = FakeUsbHub({PORT: None})
    clock = FakeClock()
    UsbPowerService(hub, clock).cycle(PORT)
    assert hub.switched == [(PORT, "off"), (PORT, "on")]
    assert clock.slept == [OFF_TIME_S]


def test_cycle_restores_power_when_interrupted() -> None:
    hub = FakeUsbHub({PORT: None})
    with pytest.raises(KeyboardInterrupt):
        UsbPowerService(hub, FakeClock(KeyboardInterrupt())).cycle(PORT)
    assert hub.switched[-1] == (PORT, "on")


def test_cycle_restores_power_when_off_fails_halfway() -> None:
    hub = FakeUsbHub({PORT: None})
    hub.fail_on = "off"
    with pytest.raises(UsbError):
        UsbPowerService(hub, FakeClock()).cycle(PORT)
    assert hub.switched[-1] == (PORT, "on")


def test_port_leading_to_a_cascaded_hub_is_never_cut() -> None:
    hub = FakeUsbHub({CASCADE: CASCADED_HUB})
    service = UsbPowerService(hub, FakeClock())
    for cut in (service.off, service.cycle):
        with pytest.raises(UsbError):
            cut(CASCADE)
    assert hub.switched == []
