"""Board names and tags in a SQLite file."""

import sqlite3
import threading
from collections.abc import Iterator
from contextlib import closing, contextmanager
from typing import TYPE_CHECKING, Final, override

from zephyr_boardfarm.domain.board import BoardId, BoardStoreError
from zephyr_boardfarm.domain.usb import UsbPort
from zephyr_boardfarm.ports.board import BoardStore

if TYPE_CHECKING:
    from pathlib import Path

SCHEMA: Final[tuple[str, ...]] = (
    """
    CREATE TABLE IF NOT EXISTS board_tag (
        serial TEXT NOT NULL,
        hub TEXT NOT NULL,
        port INTEGER NOT NULL,
        tag TEXT NOT NULL,
        PRIMARY KEY (serial, hub, port, tag)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS board_name (
        serial TEXT PRIMARY KEY,
        name TEXT NOT NULL
    )
    """,
)


class SqliteBoardStore(BoardStore):
    """``BoardStore`` backed by a SQLite file, created on first use.

    Safe to share between threads: a mutex lets one transaction run at a time. Other processes are kept
    out by the locks SQLite takes on the file.
    """

    def __init__(self, path: "Path") -> None:
        """Create the store.

        Args:
            path: SQLite file. Missing parent directories are created on first use.
        """
        self._path: Path = path
        self._mutex: threading.Lock = threading.Lock()

    @override
    def tags(self) -> dict[BoardId, list[str]]:
        tags: dict[BoardId, list[str]] = {}
        with self._transaction() as connection:
            for serial, hub, port, tag in connection.execute(
                "SELECT serial, hub, port, tag FROM board_tag ORDER BY serial, hub, port, tag"
            ):
                tags.setdefault(BoardId(serial, UsbPort(hub, port)), []).append(tag)
        return tags

    @override
    def add_tag(self, board_id: BoardId, tag: str) -> None:
        with self._transaction() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO board_tag (serial, hub, port, tag) VALUES (?, ?, ?, ?)",
                (board_id.serial, board_id.port.hub, board_id.port.number, tag),
            )

    @override
    def remove_tag(self, board_id: BoardId, tag: str) -> None:
        with self._transaction() as connection:
            connection.execute(
                "DELETE FROM board_tag WHERE serial = ? AND hub = ? AND port = ? AND tag = ?",
                (board_id.serial, board_id.port.hub, board_id.port.number, tag),
            )

    @override
    def names(self) -> dict[str, str]:
        with self._transaction() as connection:
            return dict(connection.execute("SELECT serial, name FROM board_name"))

    @override
    def set_name(self, serial: str, name: str) -> None:
        with self._transaction() as connection:
            connection.execute("INSERT OR REPLACE INTO board_name (serial, name) VALUES (?, ?)", (serial, name))

    @override
    def remove_name(self, serial: str) -> None:
        with self._transaction() as connection:
            connection.execute("DELETE FROM board_name WHERE serial = ?", (serial,))

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """Open the file for one transaction, committed unless the block raises."""
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with self._mutex, closing(sqlite3.connect(self._path)) as connection, connection:
                for statement in SCHEMA:
                    connection.execute(statement)
                yield connection
        except (OSError, sqlite3.Error) as exc:
            raise BoardStoreError(f"cannot access {self._path}: {exc}") from exc
