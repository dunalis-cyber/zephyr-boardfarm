"""Tags in a SQLite file."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from typing import TYPE_CHECKING, Final, override

from zephyr_boardfarm.domain.board import BoardId, TagStoreError
from zephyr_boardfarm.domain.usb import UsbPort
from zephyr_boardfarm.ports.board import TagStore

if TYPE_CHECKING:
    from pathlib import Path

SCHEMA: Final[str] = """
CREATE TABLE IF NOT EXISTS tag (
    serial TEXT NOT NULL,
    hub TEXT NOT NULL,
    port INTEGER NOT NULL,
    name TEXT NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (serial, hub, port, name)
)
"""


class SqliteTagStore(TagStore):
    """``TagStore`` backed by a SQLite file, created on first use. Safe to share between threads."""

    def __init__(self, path: "Path") -> None:
        """Create the store.

        Args:
            path: SQLite file. Missing parent directories are created on first use.
        """
        self._path: Path = path

    @override
    def all(self) -> dict[BoardId, dict[str, str]]:
        tags: dict[BoardId, dict[str, str]] = {}
        with self._transaction() as connection:
            for serial, hub, port, name, value in connection.execute(
                "SELECT serial, hub, port, name, value FROM tag ORDER BY serial, hub, port, name"
            ):
                tags.setdefault(BoardId(serial, UsbPort(hub, port)), {})[name] = value
        return tags

    @override
    def set(self, board_id: BoardId, name: str, value: str) -> None:
        with self._transaction() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO tag (serial, hub, port, name, value) VALUES (?, ?, ?, ?, ?)",
                (board_id.serial, board_id.port.hub, board_id.port.number, name, value),
            )

    @override
    def remove(self, board_id: BoardId, name: str) -> None:
        with self._transaction() as connection:
            connection.execute(
                "DELETE FROM tag WHERE serial = ? AND hub = ? AND port = ? AND name = ?",
                (board_id.serial, board_id.port.hub, board_id.port.number, name),
            )

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """Open the file for one transaction, committed unless the block raises."""
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self._path)) as connection, connection:
                connection.execute(SCHEMA)
                yield connection
        except (OSError, sqlite3.Error) as exc:
            raise TagStoreError(f"cannot access {self._path}: {exc}") from exc
