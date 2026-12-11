from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from zephyr_boardfarm.adapters.storage.sqlite import SqliteBoardStore
from zephyr_boardfarm.domain.board import BoardId, BoardStoreError
from zephyr_boardfarm.domain.usb import UsbPort

HERE = BoardId("42", UsbPort("3-6.3", 2))
THERE = BoardId("42", UsbPort("3-6.3", 1))
OTHER_HUB = BoardId("42", UsbPort("3-6", 2))


def test_tags_survive_a_restart(tmp_path: Path) -> None:
    path = tmp_path / "missing" / "boards.db"
    store = SqliteBoardStore(path)
    assert store.tags() == {}
    store.add_tag(HERE, "stm32h573i_dk")
    store.add_tag(HERE, "STSAFE-A120")
    store.add_tag(HERE, "STSAFE-A120")
    store.add_tag(THERE, "STSAFE-A120")
    store.add_tag(OTHER_HUB, "STSAFE-A110")
    store.remove_tag(THERE, "STSAFE-A120")
    store.remove_tag(THERE, "never-added")
    assert SqliteBoardStore(path).tags() == {HERE: ["STSAFE-A120", "stm32h573i_dk"], OTHER_HUB: ["STSAFE-A110"]}


def test_names_survive_a_restart(tmp_path: Path) -> None:
    path = tmp_path / "boards.db"
    store = SqliteBoardStore(path)
    store.set_name("42", "Old name")
    store.set_name("42", "Crypto bench 1")
    store.set_name("77", "Bench 2")
    store.remove_name("77")
    store.remove_name("never-named")
    assert SqliteBoardStore(path).names() == {"42": "Crypto bench 1"}


def test_threads_do_not_lose_tags(tmp_path: Path) -> None:
    store = SqliteBoardStore(tmp_path / "boards.db")
    tags = [f"tag-{number:03}" for number in range(100)]
    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda tag: store.add_tag(HERE, tag), tags))
    assert store.tags() == {HERE: tags}


def test_mutex_is_released_after_an_error(tmp_path: Path) -> None:
    path = tmp_path / "boards.db"
    path.mkdir()
    store = SqliteBoardStore(path)
    with pytest.raises(BoardStoreError):
        store.tags()
    path.rmdir()
    assert store.tags() == {}


def test_unreadable_file_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "boards.db"
    path.write_text("not a database, but long enough to be read as one" * 10)
    with pytest.raises(BoardStoreError):
        SqliteBoardStore(path).tags()
