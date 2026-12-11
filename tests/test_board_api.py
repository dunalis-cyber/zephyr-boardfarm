import http.client
import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

from tests.fakes.board import StubBoardInventory
from zephyr_boardfarm.adapters.http.boards import create_server
from zephyr_boardfarm.domain.board import Board, BoardId, BoardStoreError
from zephyr_boardfarm.domain.usb import UsbError, UsbPort

BOARD_ID = BoardId("42", UsbPort("3-6.3", 2))
BOARD = Board(BOARD_ID, "STLINK-V3", ["STSAFE-A120"], "stm32h573i_dk", "Bench 1")
BOARD_JSON = {
    "serial": "42",
    "port": {"hub": "3-6.3", "number": 2},
    "name": "Bench 1",
    "model": "stm32h573i_dk",
    "product": "STLINK-V3",
    "tags": ["STSAFE-A120"],
}


@contextmanager
def api(inventory: StubBoardInventory, ui: Path = Path("not-built")) -> Iterator[http.client.HTTPConnection]:
    with create_server(inventory, 0, ui) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        try:
            yield http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        finally:
            server.shutdown()
            thread.join()


def call(connection: http.client.HTTPConnection, method: str, path: str) -> tuple[int, object]:
    connection.request(method, path)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


def test_boards_are_shown() -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        assert call(connection, "GET", "/boards") == (200, [BOARD_JSON])
        assert call(connection, "GET", "/boards/42/3-6.3/2") == (200, BOARD_JSON)


def test_tag_is_added_and_removed() -> None:
    inventory = StubBoardInventory([BOARD])
    with api(inventory) as connection:
        assert call(connection, "PUT", "/boards/42/3-6.3/2/tags/STSAFE-A120") == (200, BOARD_JSON)
        assert call(connection, "DELETE", "/boards/42/3-6.3/2/tags/STSAFE-A120") == (200, {})
    assert inventory.changes == [("add", BOARD_ID, "STSAFE-A120"), ("remove", BOARD_ID, "STSAFE-A120")]


def test_board_is_named_and_unnamed() -> None:
    inventory = StubBoardInventory([BOARD])
    with api(inventory) as connection:
        assert call(connection, "PUT", "/boards/42/name/Bench%201%2Fb") == (200, {})
        assert call(connection, "DELETE", "/boards/42/name") == (200, {})
    assert inventory.changes == [("name", "42", "Bench 1/b"), ("unname", "42")]


@pytest.mark.parametrize("path", ["/", "/nope", "/boards/42", "/boards/typo/3-6.3/2", "/boards/42/3-6.3/1"])
def test_unknown_resource_is_not_found(path: str) -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        assert call(connection, "GET", path)[0] == 404


@pytest.mark.parametrize("port", ["nope/2", "3-6.3/0", "3-6.3/two"])
def test_malformed_port_is_rejected(port: str) -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        assert call(connection, "GET", f"/boards/42/{port}")[0] == 400


@pytest.mark.parametrize("error", [UsbError("no hub"), BoardStoreError("disk full")])
def test_unavailable_hardware_or_storage(error: Exception) -> None:
    with api(StubBoardInventory([], error)) as connection:
        assert call(connection, "GET", "/boards") == (503, {"error": str(error)})


def test_ports_are_shown() -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        expected = [{"port": {"hub": "3-6.3", "number": 2}, "power": "on", "device": None}]
        assert call(connection, "GET", "/ports") == (200, expected)


def test_ui_files_are_served_and_nothing_else(tmp_path: Path) -> None:
    ui = tmp_path / "ui"
    (ui / "assets").mkdir(parents=True)
    (ui / "index.html").write_text("<p>farm</p>")
    (ui / "assets" / "app.js").write_text("run()")
    (tmp_path / "secret").write_text("secret")
    with api(StubBoardInventory([BOARD]), ui) as connection:
        for path, content_type, body in (
            ("/", "text/html", b"<p>farm</p>"),
            ("/assets/app.js", "text/javascript", b"run()"),
        ):
            connection.request("GET", path)
            response = connection.getresponse()
            assert (response.status, response.headers["Content-Type"], response.read()) == (200, content_type, body)
        for path in ("/../secret", "/%2e%2e/secret", "/..%2fsecret", "//etc/passwd", "/%2fetc%2fpasswd", "/assets"):
            assert call(connection, "GET", path)[0] == 404


def test_missing_ui_says_how_to_build_it() -> None:
    with api(StubBoardInventory([])) as connection:
        status, body = call(connection, "GET", "/")
    assert status == 404
    assert "npm run build" in str(body)
