import pytest

from tests.fakes.board import FakeBoardStore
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


def service(store: FakeBoardStore) -> BoardInventoryService:
    return BoardInventoryService(StubUsbPower(STATUSES), store, "3-6")


def test_boards_are_plugged_devices_with_a_serial_then_undetected_tagged_ones() -> None:
    store = FakeBoardStore({PLUGGED: ["STSAFE-A120"], MOVED: ["STSAFE-A110"]})
    assert service(store).boards() == [
        Board(PLUGGED, None, "stm32h573i_dk", "STLINK-V3", ["STSAFE-A120"]),
        Board(MOVED, None, None, None, ["STSAFE-A110"]),
    ]


def test_ports_include_empty_ones_and_devices_without_a_serial() -> None:
    assert service(FakeBoardStore()).ports() == STATUSES


def test_tags_do_not_follow_a_board_to_another_port() -> None:
    inventory = service(FakeBoardStore({MOVED: ["STSAFE-A110"]}))
    assert inventory.board(PLUGGED).tags == []
    assert inventory.board(MOVED).tags == ["STSAFE-A110"]


def test_tag_is_added_once_and_removed() -> None:
    inventory = service(FakeBoardStore())
    inventory.add_tag(PLUGGED, "STSAFE-A120")
    inventory.add_tag(PLUGGED, "STSAFE-A120")
    assert inventory.board(PLUGGED).tags == ["STSAFE-A120"]
    inventory.remove_tag(PLUGGED, "STSAFE-A120")
    assert inventory.board(PLUGGED).tags == []


def test_undetected_board_can_still_be_tagged() -> None:
    store = FakeBoardStore({MOVED: ["frdm_mcxn947"]})
    service(store).add_tag(MOVED, "jlink")
    assert store.saved_tags[MOVED] == ["frdm_mcxn947", "jlink"]


def test_unknown_board_cannot_be_tagged() -> None:
    store = FakeBoardStore()
    with pytest.raises(UnknownBoardError):
        service(store).add_tag(TYPO, "STSAFE-A120")
    with pytest.raises(UnknownBoardError):
        service(store).remove_tag(TYPO, "STSAFE-A120")
    assert store.saved_tags == {}


@pytest.mark.parametrize("tag", ["", "STSAFE A120", "-a", "a/b", "a\n", "é", "a" * 65])
def test_malformed_tag_is_rejected(tag: str) -> None:
    store = FakeBoardStore()
    with pytest.raises(ValueError):
        service(store).add_tag(PLUGGED, tag)
    assert store.saved_tags == {}


def test_name_follows_a_board_on_every_port() -> None:
    inventory = service(FakeBoardStore({MOVED: ["STSAFE-A110"]}))
    inventory.set_name("42", "Old name")
    inventory.set_name("42", "Crypto bench 1")
    assert [board.name for board in inventory.boards()] == ["Crypto bench 1", "Crypto bench 1"]
    inventory.remove_name("42")
    assert [board.name for board in inventory.boards()] == [None, None]


def test_unknown_board_cannot_be_named() -> None:
    store = FakeBoardStore()
    with pytest.raises(UnknownBoardError):
        service(store).set_name("typo", "Bench")
    assert store.saved_names == {}


@pytest.mark.parametrize("name", ["", " ", " bench", "a\nb", "a" * 65])
def test_malformed_name_is_rejected(name: str) -> None:
    store = FakeBoardStore()
    with pytest.raises(ValueError):
        service(store).set_name("42", name)
    assert store.saved_names == {}
