import http.client
import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager

import pytest

from tests.fakes.board import StubBoardInventory
from zephyr_boardfarm.adapters.http.boards import create_server
from zephyr_boardfarm.domain.board import Board, BoardId, TagStoreError
from zephyr_boardfarm.domain.usb import UsbError, UsbPort

BOARD_ID = BoardId("42", UsbPort("3-6.3", 2))
BOARD = Board(BOARD_ID, "STLINK-V3", {"stsafe": "a120"})
BOARD_JSON = {
    "serial": "42",
    "port": {"hub": "3-6.3", "number": 2},
    "product": "STLINK-V3",
    "tags": {"stsafe": "a120"},
}


@contextmanager
def api(inventory: StubBoardInventory) -> Iterator[http.client.HTTPConnection]:
    with create_server(inventory, 0) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        try:
            yield http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        finally:
            server.shutdown()
            thread.join()


def call(connection: http.client.HTTPConnection, method: str, path: str, body: str | None = None) -> tuple[int, object]:
    connection.request(method, path, body)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


def test_boards_are_shown() -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        assert call(connection, "GET", "/boards") == (200, [BOARD_JSON])
        assert call(connection, "GET", "/boards/42/3-6.3/2") == (200, BOARD_JSON)


def test_tag_is_set_and_removed() -> None:
    inventory = StubBoardInventory([BOARD])
    with api(inventory) as connection:
        assert call(connection, "PUT", "/boards/42/3-6.3/2/tags/stsafe", '{"value": "a120"}') == (200, BOARD_JSON)
        assert call(connection, "DELETE", "/boards/42/3-6.3/2/tags/stsafe") == (200, {})
    assert inventory.changes == [("set", BOARD_ID, "stsafe", "a120"), ("remove", BOARD_ID, "stsafe")]


@pytest.mark.parametrize("path", ["/", "/nope", "/boards/42", "/boards/typo/3-6.3/2", "/boards/42/3-6.3/1"])
def test_unknown_resource_is_not_found(path: str) -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        assert call(connection, "GET", path)[0] == 404


@pytest.mark.parametrize("port", ["nope/2", "3-6.3/0", "3-6.3/two"])
def test_malformed_port_is_rejected(port: str) -> None:
    with api(StubBoardInventory([BOARD])) as connection:
        assert call(connection, "GET", f"/boards/42/{port}")[0] == 400


@pytest.mark.parametrize("body", [None, "", "nope", "[]", "{}", '{"value": 1}', json.dumps({"value": "a" * 5000})])
def test_malformed_body_is_rejected(body: str | None) -> None:
    inventory = StubBoardInventory([BOARD])
    with api(inventory) as connection:
        assert call(connection, "PUT", "/boards/42/3-6.3/2/tags/stsafe", body)[0] == 400
    assert inventory.changes == []


@pytest.mark.parametrize("error", [UsbError("no hub"), TagStoreError("disk full")])
def test_unavailable_hardware_or_storage(error: Exception) -> None:
    with api(StubBoardInventory([], error)) as connection:
        assert call(connection, "GET", "/boards") == (503, {"error": str(error)})
