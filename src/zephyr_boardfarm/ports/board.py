"""Boards: where their tags are kept, and what the domain offers on them."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from zephyr_boardfarm.domain.board import Board, BoardId
    from zephyr_boardfarm.domain.usb import PortStatus


class TagStore(Protocol):
    """Keeps the tags of every board. Each change is atomic and durable."""

    def all(self) -> "dict[BoardId, list[str]]":
        """Read the tags of every tagged board, in alphabetical order.

        Raises:
            TagStoreError: If the tags cannot be read.
        """
        ...

    def add(self, board_id: "BoardId", tag: str) -> None:
        """Add a tag to a board. Does nothing when the board already has it.

        Args:
            board_id: Board, at the port it is plugged into.
            tag: Tag to add.

        Raises:
            TagStoreError: If the tag cannot be saved.
        """
        ...

    def remove(self, board_id: "BoardId", tag: str) -> None:
        """Remove a tag from a board. Does nothing when the board does not have it.

        Args:
            board_id: Board, at the port it is plugged into.
            tag: Tag to remove.

        Raises:
            TagStoreError: If the change cannot be saved.
        """
        ...


class BoardInventory(Protocol):
    """Shows the boards of the farm and edits their tags.

    Every method raises ``UsbError`` if the hub cannot be read and ``TagStoreError`` if the tags cannot.
    """

    def ports(self) -> "list[PortStatus]":
        """Read every port boards can be plugged into, empty ones included."""
        ...

    def boards(self) -> "list[Board]":
        """List the boards plugged in, then those tagged on a port where they are not detected."""
        ...

    def board(self, board_id: "BoardId") -> "Board":
        """Return a board.

        Args:
            board_id: Board, at the port it is plugged into.

        Raises:
            UnknownBoardError: If the board is neither plugged into that port nor tagged on it.
        """
        ...

    def add_tag(self, board_id: "BoardId", tag: str) -> None:
        """Add a tag to a board. Does nothing when the board already has it.

        Args:
            board_id: Board, at the port it is plugged into.
            tag: Tag to add.

        Raises:
            UnknownBoardError: If the board is neither plugged into that port nor tagged on it.
            ValueError: If the tag is malformed.
        """
        ...

    def remove_tag(self, board_id: "BoardId", tag: str) -> None:
        """Remove a tag from a board. Does nothing when the board does not have it.

        Args:
            board_id: Board, at the port it is plugged into.
            tag: Tag to remove.

        Raises:
            UnknownBoardError: If the board is neither plugged into that port nor tagged on it.
        """
        ...
