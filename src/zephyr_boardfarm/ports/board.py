"""Boards: where their names and tags are kept, and what the domain offers on them."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from zephyr_boardfarm.domain.board import Board, BoardId
    from zephyr_boardfarm.domain.usb import PortStatus


class BoardStore(Protocol):
    """Keeps the name and the tags of every board. Each change is atomic and durable."""

    def tags(self) -> "dict[BoardId, list[str]]":
        """Read the tags of every tagged board, in alphabetical order.

        Raises:
            BoardStoreError: If the tags cannot be read.
        """
        ...

    def add_tag(self, board_id: "BoardId", tag: str) -> None:
        """Add a tag to a board. Does nothing when the board already has it.

        Args:
            board_id: Board, at the port it is plugged into.
            tag: Tag to add.

        Raises:
            BoardStoreError: If the tag cannot be saved.
        """
        ...

    def remove_tag(self, board_id: "BoardId", tag: str) -> None:
        """Remove a tag from a board. Does nothing when the board does not have it.

        Args:
            board_id: Board, at the port it is plugged into.
            tag: Tag to remove.

        Raises:
            BoardStoreError: If the change cannot be saved.
        """
        ...

    def names(self) -> dict[str, str]:
        """Read the name of every named board, by serial number.

        Raises:
            BoardStoreError: If the names cannot be read.
        """
        ...

    def set_name(self, serial: str, name: str) -> None:
        """Name a board, replacing its previous name.

        Args:
            serial: Serial number of the board.
            name: New name.

        Raises:
            BoardStoreError: If the name cannot be saved.
        """
        ...

    def remove_name(self, serial: str) -> None:
        """Forget the name of a board. Does nothing when it has none.

        Args:
            serial: Serial number of the board.

        Raises:
            BoardStoreError: If the change cannot be saved.
        """
        ...


class BoardInventory(Protocol):
    """Shows the boards of the farm and edits their names and tags.

    Every method raises ``UsbError`` if the hub cannot be read and ``BoardStoreError`` if the names
    and tags cannot.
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

    def set_name(self, serial: str, name: str) -> None:
        """Name a board, replacing its previous name. The name follows the board from port to port.

        Args:
            serial: Serial number of the board.
            name: New name.

        Raises:
            UnknownBoardError: If no board with this serial number is plugged in or tagged.
            ValueError: If the name is malformed.
        """
        ...

    def remove_name(self, serial: str) -> None:
        """Forget the name of a board. Does nothing when it has none.

        Args:
            serial: Serial number of the board.
        """
        ...
