"""Boards: where their tags are kept, and what the domain offers on them."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from zephyr_boardfarm.domain.board import Board, BoardId


class TagStore(Protocol):
    """Keeps the tags of every board. Each change is atomic and durable."""

    def all(self) -> "dict[BoardId, dict[str, str]]":
        """Read the tags of every tagged board, by tag name.

        Raises:
            TagStoreError: If the tags cannot be read.
        """
        ...

    def set(self, board_id: "BoardId", name: str, value: str) -> None:
        """Add a tag to a board, or change its value.

        Args:
            board_id: Board, at the port it is plugged into.
            name: Tag name.
            value: New value.

        Raises:
            TagStoreError: If the tag cannot be saved.
        """
        ...

    def remove(self, board_id: "BoardId", name: str) -> None:
        """Remove a tag from a board. Does nothing when the board does not have it.

        Args:
            board_id: Board, at the port it is plugged into.
            name: Tag name.

        Raises:
            TagStoreError: If the change cannot be saved.
        """
        ...


class BoardInventory(Protocol):
    """Shows the boards of the farm and edits their tags.

    Every method raises ``UsbError`` if the hub cannot be read and ``TagStoreError`` if the tags cannot.
    """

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

    def set_tag(self, board_id: "BoardId", name: str, value: str) -> None:
        """Add a tag to a board, or change its value.

        Args:
            board_id: Board, at the port it is plugged into.
            name: Tag name.
            value: New value.

        Raises:
            UnknownBoardError: If the board is neither plugged into that port nor tagged on it.
            ValueError: If the tag is malformed.
        """
        ...

    def remove_tag(self, board_id: "BoardId", name: str) -> None:
        """Remove a tag from a board. Does nothing when the board does not have it.

        Args:
            board_id: Board, at the port it is plugged into.
            name: Tag name.

        Raises:
            UnknownBoardError: If the board is neither plugged into that port nor tagged on it.
        """
        ...
