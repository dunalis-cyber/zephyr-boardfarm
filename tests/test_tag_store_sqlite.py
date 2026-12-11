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
    store.set(HERE, "stsafe", "a110")
    store.set(HERE, "stsafe", "a120")
    store.set(HERE, "model", "stm32h573i_dk")
    store.set(THERE, "stsafe", "a100")
    store.set(OTHER_HUB, "stsafe", "a200")
    store.remove(THERE, "stsafe")
    store.remove(THERE, "never-set")
    assert SqliteTagStore(path).all() == {
        HERE: {"model": "stm32h573i_dk", "stsafe": "a120"},
        OTHER_HUB: {"stsafe": "a200"},
    }


def test_unreadable_file_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "boards.db"
    path.write_text("not a database, but long enough to be read as one" * 10)
    with pytest.raises(TagStoreError):
        SqliteTagStore(path).all()
