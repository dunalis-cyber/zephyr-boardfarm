from zephyr_boardfarm.domain.board import Board, BoardId, UnknownBoardError


class FakeTagStore:
    def __init__(self, tags: dict[BoardId, dict[str, str]] | None = None) -> None:
        self.tags: dict[BoardId, dict[str, str]] = tags or {}

    def all(self) -> dict[BoardId, dict[str, str]]:
        return {board_id: dict(tags) for board_id, tags in self.tags.items()}

    def set(self, board_id: BoardId, name: str, value: str) -> None:
        self.tags.setdefault(board_id, {})[name] = value

    def remove(self, board_id: BoardId, name: str) -> None:
        self.tags.get(board_id, {}).pop(name, None)


class StubBoardInventory:
    """Serves the given boards and records the changes. Raises the given error instead, if any."""

    def __init__(self, boards: list[Board], error: Exception | None = None) -> None:
        self._boards: list[Board] = boards
        self._error: Exception | None = error
        self.changes: list[tuple[str | BoardId, ...]] = []

    def boards(self) -> list[Board]:
        if self._error is not None:
            raise self._error
        return self._boards

    def board(self, board_id: BoardId) -> Board:
        for board in self.boards():
            if board.id == board_id:
                return board
        raise UnknownBoardError("unknown")

    def set_tag(self, board_id: BoardId, name: str, value: str) -> None:
        self.changes.append(("set", self.board(board_id).id, name, value))

    def remove_tag(self, board_id: BoardId, name: str) -> None:
        self.changes.append(("remove", self.board(board_id).id, name))
