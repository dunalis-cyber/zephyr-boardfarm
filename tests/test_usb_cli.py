import argparse

import pytest

from tests.fakes.usb import StubUsbPower
from zephyr_boardfarm.adapters.cli.usb import add_usb_arguments, run_usb
from zephyr_boardfarm.domain.usb import PortStatus, UsbDevice, UsbError, UsbPort


def run(usb: StubUsbPower, *argv: str) -> int:
    parser = argparse.ArgumentParser()
    add_usb_arguments(parser)
    return run_usb(parser.parse_args(argv), usb)


def test_list_prints_one_line_per_port(capsys: pytest.CaptureFixture[str]) -> None:
    device = UsbDevice("3-6.1", "0483", "374e", "STLINK-V3", "42")
    usb = StubUsbPower([PortStatus(UsbPort("3-6", 1), "on", device), PortStatus(UsbPort("3-6", 2), "off", None)])
    assert run(usb, "list", "3-6") == 0
    assert [line.split() for line in capsys.readouterr().out.splitlines()] == [
        ["3-6", "1", "on", "0483:374e", "STLINK-V3", "42"],
        ["3-6", "2", "off", "-"],
    ]


@pytest.mark.parametrize("action", ["on", "off", "cycle"])
def test_action_is_forwarded(action: str) -> None:
    usb = StubUsbPower()
    assert run(usb, action, "3-6.3", "2") == 0
    assert usb.calls == [(action, UsbPort("3-6.3", 2))]


def test_errors_go_to_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    assert run(StubUsbPower(error=UsbError("refused")), "off", "3-6", "1") == 1
    assert run(StubUsbPower(), "off", "nope", "1") == 1
    assert capsys.readouterr().err.startswith("boardfarm: refused\nboardfarm: invalid hub location")
