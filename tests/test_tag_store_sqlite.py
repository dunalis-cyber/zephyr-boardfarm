from pathlib import Path

import pytest

from zephyr_boardfarm.adapters.storage.sqlite import SqliteTagStore
from zephyr_boardfarm.domain.board import BoardId, TagStoreError
from zephyr_boardfarm.domain.usb import UsbPort

HERE = BoardId("42", UsbPort("3-6.3", 2))
THERE = BoardId("42", UsbPort("3-6.3", 1))
OTHER_HUB = BoardId("42", UsbPort("3-6", 2))


def test_tags_survive_a_restart(tmp_path: Path) -> None:
    path = tmp_path / "missing" / "boards.db"
    store = SqliteTagStore(path)
    assert store.all() == {}
    store.add(HERE, "stm32h573i_dk")
    store.add(HERE, "STSAFE-A120")
    store.add(HERE, "STSAFE-A120")
    store.add(THERE, "STSAFE-A120")
    store.add(OTHER_HUB, "STSAFE-A110")
    store.remove(THERE, "STSAFE-A120")
    store.remove(THERE, "never-added")
    assert SqliteTagStore(path).all() == {HERE: ["STSAFE-A120", "stm32h573i_dk"], OTHER_HUB: ["STSAFE-A110"]}


def test_unreadable_file_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "boards.db"
    path.write_text("not a database, but long enough to be read as one" * 10)
    with pytest.raises(TagStoreError):
        SqliteTagStore(path).all()
