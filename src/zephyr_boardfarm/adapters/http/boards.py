"""The HTTP API on boards and their tags.

- ``GET /boards`` lists the boards.
- ``GET /boards/<serial>/<hub>/<port>`` shows a board.
- ``PUT /boards/<serial>/<hub>/<port>/tags/<name>`` adds or changes a tag, with a body like
  ``{"value": "a120"}``, and answers with the updated board.
- ``DELETE /boards/<serial>/<hub>/<port>/tags/<name>`` removes a tag and answers with ``{}``.

Errors answer with ``{"error": "..."}``.
"""

import json
from dataclasses import asdict
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import TYPE_CHECKING, Final
from urllib.parse import unquote, urlsplit

from zephyr_boardfarm.domain.board import Board, BoardId, TagStoreError, UnknownBoardError
from zephyr_boardfarm.domain.usb import UsbError, UsbPort

if TYPE_CHECKING:
    import socket
    from socketserver import BaseServer

    from zephyr_boardfarm.ports.board import BoardInventory

# There is no authentication: only this machine may connect.
HOST: Final[str] = "127.0.0.1"
MAX_BODY_BYTES: Final[int] = 4096


def create_server(inventory: "BoardInventory", port: int) -> ThreadingHTTPServer:
    """Create the API server, listening on this machine only.

    Args:
        inventory: Service the API exposes.
        port: TCP port to listen on, 0 to pick a free one.

    Returns:
        The server, already bound. Requests are answered once ``serve_forever`` runs.
    """
    return ThreadingHTTPServer((HOST, port), partial(_Handler, inventory))


class _Handler(BaseHTTPRequestHandler):
    def __init__(
        self, inventory: "BoardInventory", request: "socket.socket", client: tuple[str, int], server: "BaseServer"
    ) -> None:
        self._inventory: BoardInventory = inventory
        super().__init__(request, client, server)  # answers the request before returning

    def do_GET(self) -> None:
        self._answer()

    def do_PUT(self) -> None:
        self._answer()

    def do_DELETE(self) -> None:
        self._answer()

    def _answer(self) -> None:
        try:
            self._send(HTTPStatus.OK, self._route())
        except (LookupError, UnknownBoardError) as exc:
            self._send(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except ValueError as exc:
            self._send(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except (UsbError, TagStoreError) as exc:
            self._send(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})

    def _route(self) -> object:
        path: list[str] = [unquote(segment) for segment in urlsplit(self.path).path.strip("/").split("/")]
        match self.command, path:
            case "GET", ["boards"]:
                return [_to_json(board) for board in self._inventory.boards()]
            case "GET", ["boards", serial, hub, port]:
                return _to_json(self._inventory.board(_board_id(serial, hub, port)))
            case "PUT", ["boards", serial, hub, port, "tags", name]:
                board_id: BoardId = _board_id(serial, hub, port)
                self._inventory.set_tag(board_id, name, self._read_value())
                return _to_json(self._inventory.board(board_id))
            case "DELETE", ["boards", serial, hub, port, "tags", name]:
                self._inventory.remove_tag(_board_id(serial, hub, port), name)
                return {}
            case _:
                raise LookupError("no such resource")

    def _read_value(self) -> str:
        length: int = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= MAX_BODY_BYTES:
            raise ValueError(f"expected a body of 1 to {MAX_BODY_BYTES} bytes")
        match json.loads(self.rfile.read(length)):
            case {"value": str() as value}:
                return value
            case _:
                raise ValueError('expected a body like {"value": "a120"}')

    def _send(self, status: HTTPStatus, body: object) -> None:
        data: bytes = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def _board_id(serial: str, hub: str, port: str) -> BoardId:
    return BoardId(serial, UsbPort(hub, int(port)))


def _to_json(board: Board) -> dict[str, object]:
    return {**asdict(board.id), "product": board.product, "tags": dict(board.tags)}
