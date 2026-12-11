import pytest

from tests.fakes.board import FakeTagStore
from tests.fakes.usb import StubUsbPower
from zephyr_boardfarm.domain.board import Board, BoardId, UnknownBoardError
from zephyr_boardfarm.domain.board_inventory import BoardInventoryService
from zephyr_boardfarm.domain.usb import PortStatus, UsbDevice, UsbPort

PORT = UsbPort("3-6.3", 2)
PLUGGED = BoardId("42", PORT)
MOVED = BoardId("42", UsbPort("3-6.3", 1))
TYPO = BoardId("typo", PORT)
STATUSES = [
    PortStatus(UsbPort("3-6", 1), "on", None),
    PortStatus(PORT, "on", UsbDevice("3-6.3.2", "0483", "374e", "STLINK-V3", "42", volume="DIS_H573II")),
    PortStatus(UsbPort("3-6", 4), "on", UsbDevice("3-6.4", "046d", "c018", "Mouse", "")),
]


def service(store: FakeTagStore) -> BoardInventoryService:
    return BoardInventoryService(StubUsbPower(STATUSES), store, "3-6")


def test_boards_are_plugged_devices_with_a_serial_then_undetected_tagged_ones() -> None:
    store = FakeTagStore({PLUGGED: ["STSAFE-A120"], MOVED: ["STSAFE-A110"]})
    assert service(store).boards() == [
        Board(PLUGGED, "STLINK-V3", ["STSAFE-A120"], "stm32h573i_dk"),
        Board(MOVED, None, ["STSAFE-A110"]),
    ]


def test_ports_include_empty_ones_and_devices_without_a_serial() -> None:
    assert service(FakeTagStore()).ports() == STATUSES


def test_tags_do_not_follow_a_board_to_another_port() -> None:
    inventory = service(FakeTagStore({MOVED: ["STSAFE-A110"]}))
    assert inventory.board(PLUGGED).tags == []
    assert inventory.board(MOVED).tags == ["STSAFE-A110"]


def test_tag_is_added_once_and_removed() -> None:
    inventory = service(FakeTagStore())
    inventory.add_tag(PLUGGED, "STSAFE-A120")
    inventory.add_tag(PLUGGED, "STSAFE-A120")
    assert inventory.board(PLUGGED).tags == ["STSAFE-A120"]
    inventory.remove_tag(PLUGGED, "STSAFE-A120")
    assert inventory.board(PLUGGED).tags == []


def test_undetected_board_can_still_be_tagged() -> None:
    store = FakeTagStore({MOVED: ["frdm_mcxn947"]})
    service(store).add_tag(MOVED, "jlink")
    assert store.tags[MOVED] == ["frdm_mcxn947", "jlink"]


def test_unknown_board_cannot_be_tagged() -> None:
    store = FakeTagStore()
    with pytest.raises(UnknownBoardError):
        service(store).add_tag(TYPO, "STSAFE-A120")
    with pytest.raises(UnknownBoardError):
        service(store).remove_tag(TYPO, "STSAFE-A120")
    assert store.tags == {}


@pytest.mark.parametrize("tag", ["", "STSAFE A120", "-a", "a/b", "a\n", "é", "a" * 65])
def test_malformed_tag_is_rejected(tag: str) -> None:
    store = FakeTagStore()
    with pytest.raises(ValueError):
        service(store).add_tag(PLUGGED, tag)
    assert store.tags == {}
