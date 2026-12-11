from zephyr_boardfarm.domain.board import Board, BoardId, UnknownBoardError
from zephyr_boardfarm.domain.usb import PortStatus


class FakeBoardStore:
    def __init__(self, tags: dict[BoardId, list[str]] | None = None) -> None:
        self.saved_tags: dict[BoardId, list[str]] = tags or {}
        self.saved_names: dict[str, str] = {}

    def tags(self) -> dict[BoardId, list[str]]:
        return {board_id: sorted(tags) for board_id, tags in self.saved_tags.items() if tags}

    def add_tag(self, board_id: BoardId, tag: str) -> None:
        if tag not in self.saved_tags.setdefault(board_id, []):
            self.saved_tags[board_id].append(tag)

    def remove_tag(self, board_id: BoardId, tag: str) -> None:
        self.saved_tags[board_id] = [kept for kept in self.saved_tags.get(board_id, []) if kept != tag]

    def names(self) -> dict[str, str]:
        return dict(self.saved_names)

    def set_name(self, serial: str, name: str) -> None:
        self.saved_names[serial] = name

    def remove_name(self, serial: str) -> None:
        self.saved_names.pop(serial, None)


class StubBoardInventory:
    """Serves the given boards and records the changes. Raises the given error instead, if any."""

    def __init__(self, boards: list[Board], error: Exception | None = None) -> None:
        self._boards: list[Board] = boards
        self._error: Exception | None = error
        self.changes: list[tuple[str | BoardId, ...]] = []

    def ports(self) -> list[PortStatus]:
        return [PortStatus(board.id.port, "on", None) for board in self.boards()]

    def boards(self) -> list[Board]:
        if self._error is not None:
            raise self._error
        return self._boards

    def board(self, board_id: BoardId) -> Board:
        for board in self.boards():
            if board.id == board_id:
                return board
        raise UnknownBoardError("unknown")

    def add_tag(self, board_id: BoardId, tag: str) -> None:
        self.changes.append(("add", self.board(board_id).id, tag))

    def remove_tag(self, board_id: BoardId, tag: str) -> None:
        self.changes.append(("remove", self.board(board_id).id, tag))

    def set_name(self, serial: str, name: str) -> None:
        self.changes.append(("name", serial, name))

    def remove_name(self, serial: str) -> None:
        self.changes.append(("unname", serial))
