"""Use cases on the boards of the farm."""

from typing import TYPE_CHECKING, override

from zephyr_boardfarm.domain.board import Board, BoardId, UnknownBoardError, check_tag, model_of
from zephyr_boardfarm.ports.board import BoardInventory, TagStore

if TYPE_CHECKING:
    from zephyr_boardfarm.domain.usb import PortStatus, UsbDevice
    from zephyr_boardfarm.ports.usb import UsbPower


class BoardInventoryService(BoardInventory):
    """``BoardInventory`` joining what is plugged into a hub with the stored tags.

    A device without a serial number cannot be told from another one, so it is not a board.
    """

    def __init__(self, usb: "UsbPower", store: TagStore, hub: str) -> None:
        """Create the service.

        Args:
            usb: Access to the ports of the hub.
            store: Where the tags are kept.
            hub: Kernel location of the hub boards are plugged into.
        """
        self._usb: UsbPower = usb
        self._store: TagStore = store
        self._hub: str = hub

    @override
    def ports(self) -> "list[PortStatus]":
        return self._usb.statuses(self._hub)

    @override
    def boards(self) -> list[Board]:
        tags: dict[BoardId, list[str]] = self._store.all()
        found: list[Board] = []
        for status in self.ports():
            device: UsbDevice | None = status.device
            if device is not None and device.serial:
                board_id: BoardId = BoardId(device.serial, status.port)
                found.append(Board(board_id, device.product, tags.pop(board_id, []), model_of(device.volume)))
        return found + [Board(board_id, None, board_tags) for board_id, board_tags in tags.items()]

    @override
    def board(self, board_id: BoardId) -> Board:
        for board in self.boards():
            if board.id == board_id:
                return board
        raise UnknownBoardError(f"no board {board_id}")

    @override
    def add_tag(self, board_id: BoardId, tag: str) -> None:
        check_tag(tag)
        self._store.add(self.board(board_id).id, tag)

    @override
    def remove_tag(self, board_id: BoardId, tag: str) -> None:
        self._store.remove(self.board(board_id).id, tag)
