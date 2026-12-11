"""Use cases on the boards of the farm."""

from typing import TYPE_CHECKING, override

from zephyr_boardfarm.domain.board import Board, BoardId, UnknownBoardError, check_name, check_tag, model_of
from zephyr_boardfarm.ports.board import BoardInventory, BoardStore

if TYPE_CHECKING:
    from zephyr_boardfarm.domain.usb import PortStatus, UsbDevice
    from zephyr_boardfarm.ports.usb import UsbPower


class BoardInventoryService(BoardInventory):
    """``BoardInventory`` joining what is plugged into a hub with the stored names and tags.

    A device without a serial number cannot be told from another one, so it is not a board.
    """

    def __init__(self, usb: "UsbPower", store: BoardStore, hub: str) -> None:
        """Create the service.

        Args:
            usb: Access to the ports of the hub.
            store: Where the names and tags are kept.
            hub: Kernel location of the hub boards are plugged into.
        """
        self._usb: UsbPower = usb
        self._store: BoardStore = store
        self._hub: str = hub

    @override
    def ports(self) -> "list[PortStatus]":
        return self._usb.statuses(self._hub)

    @override
    def boards(self) -> list[Board]:
        tags: dict[BoardId, list[str]] = self._store.tags()
        names: dict[str, str] = self._store.names()
        found: list[Board] = []
        for status in self.ports():
            device: UsbDevice | None = status.device
            if device is not None and device.serial:
                board_id: BoardId = BoardId(device.serial, status.port)
                found.append(
                    Board(
                        id=board_id,
                        name=names.get(device.serial),
                        model=model_of(device.volume),
                        product=device.product,
                        tags=tags.pop(board_id, []),
                    )
                )
        for board_id, board_tags in tags.items():  # those left are not detected
            found.append(Board(id=board_id, name=names.get(board_id.serial), model=None, product=None, tags=board_tags))
        return found

    @override
    def board(self, board_id: BoardId) -> Board:
        for board in self.boards():
            if board.id == board_id:
                return board
        raise UnknownBoardError(f"no board {board_id}")

    @override
    def add_tag(self, board_id: BoardId, tag: str) -> None:
        check_tag(tag)
        self.board(board_id)  # raises when unknown
        self._store.add_tag(board_id, tag)

    @override
    def remove_tag(self, board_id: BoardId, tag: str) -> None:
        self.board(board_id)  # raises when unknown
        self._store.remove_tag(board_id, tag)

    @override
    def set_name(self, serial: str, name: str) -> None:
        check_name(name)
        if all(board.id.serial != serial for board in self.boards()):
            raise UnknownBoardError(f"no board {serial!r}")
        self._store.set_name(serial, name)

    @override
    def remove_name(self, serial: str) -> None:
        self._store.remove_name(serial)
