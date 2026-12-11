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
    PortStatus(PORT, "on", UsbDevice("3-6.3.2", "0483", "374e", "STLINK-V3", "42")),
    PortStatus(UsbPort("3-6", 4), "on", UsbDevice("3-6.4", "046d", "c018", "Mouse", "")),
]


def service(store: FakeTagStore) -> BoardInventoryService:
    return BoardInventoryService(StubUsbPower(STATUSES), store, "3-6")


def test_boards_are_plugged_devices_with_a_serial_then_undetected_tagged_ones() -> None:
    store = FakeTagStore({PLUGGED: {"stsafe": "a120"}, MOVED: {"stsafe": "a110"}})
    assert service(store).boards() == [
        Board(PLUGGED, "STLINK-V3", {"stsafe": "a120"}),
        Board(MOVED, None, {"stsafe": "a110"}),
    ]


def test_tags_do_not_follow_a_board_to_another_port() -> None:
    inventory = service(FakeTagStore({MOVED: {"stsafe": "a110"}}))
    assert inventory.board(PLUGGED).tags == {}
    assert inventory.board(MOVED).tags == {"stsafe": "a110"}


def test_tag_is_added_changed_and_removed() -> None:
    inventory = service(FakeTagStore())
    inventory.set_tag(PLUGGED, "stsafe", "a110")
    inventory.set_tag(PLUGGED, "stsafe", "a120")
    assert inventory.board(PLUGGED).tags == {"stsafe": "a120"}
    inventory.remove_tag(PLUGGED, "stsafe")
    assert inventory.board(PLUGGED).tags == {}


def test_undetected_board_can_still_be_tagged() -> None:
    store = FakeTagStore({MOVED: {"model": "frdm_mcxn947"}})
    service(store).set_tag(MOVED, "probe", "jlink")
    assert store.tags[MOVED] == {"model": "frdm_mcxn947", "probe": "jlink"}


def test_unknown_board_cannot_be_tagged() -> None:
    store = FakeTagStore()
    with pytest.raises(UnknownBoardError):
        service(store).set_tag(TYPO, "stsafe", "")
    with pytest.raises(UnknownBoardError):
        service(store).remove_tag(TYPO, "stsafe")
    assert store.tags == {}


@pytest.mark.parametrize(
    ("name", "value"), [("", ""), ("ST SAFE", ""), ("a" * 65, ""), ("ok", "a\nb"), ("ok", "a" * 257)]
)
def test_malformed_tag_is_rejected(name: str, value: str) -> None:
    store = FakeTagStore()
    with pytest.raises(ValueError):
        service(store).set_tag(PLUGGED, name, value)
    assert store.tags == {}
