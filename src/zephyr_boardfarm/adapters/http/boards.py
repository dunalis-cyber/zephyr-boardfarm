"""The HTTP API on boards, their names and tags, and the web UI using it.

- ``GET /ports`` lists every port of the hub, empty ones included.
- ``GET /boards`` lists the boards.
- ``GET /boards/<serial>/<hub>/<port>`` shows a board.
- ``PUT /boards/<serial>/<hub>/<port>/tags/<tag>`` adds a tag and answers with the updated board.
- ``DELETE /boards/<serial>/<hub>/<port>/tags/<tag>`` removes a tag and answers with ``{}``.
- ``PUT /boards/<serial>/name/<name>`` names a board, on any port, and answers with ``{}``.
- ``DELETE /boards/<serial>/name`` forgets this name and answers with ``{}``.

Errors answer with ``{"error": "..."}``. Any other GET is a file of the web UI, built from ``web/``.
"""

import json
import mimetypes
from dataclasses import asdict
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import TYPE_CHECKING, Final
from urllib.parse import unquote, urlsplit

from zephyr_boardfarm.domain.board import Board, BoardId, BoardStoreError, UnknownBoardError
from zephyr_boardfarm.domain.usb import UsbError, UsbPort

if TYPE_CHECKING:
    import socket
    from socketserver import BaseServer

    from zephyr_boardfarm.ports.board import BoardInventory

# There is no authentication: only this machine may connect.
HOST: Final[str] = "127.0.0.1"
UI_DIR: Final[Path] = Path(__file__).parent / "static"


def create_server(inventory: "BoardInventory", port: int, ui: Path = UI_DIR) -> ThreadingHTTPServer:
    """Create the API and web UI server, listening on this machine only.

    Args:
        inventory: Service the API exposes.
        port: TCP port to listen on, 0 to pick a free one.
        ui: Directory of the built web UI.

    Returns:
        The server, already bound. Requests are answered once ``serve_forever`` runs.
    """
    return ThreadingHTTPServer((HOST, port), partial(_Handler, inventory, ui.resolve()))


class _NotFoundError(Exception):
    """A path that leads to nothing."""


class _Handler(BaseHTTPRequestHandler):
    def __init__(
        self,
        inventory: "BoardInventory",
        ui: Path,
        request: "socket.socket",
        client: tuple[str, int],
        server: "BaseServer",
    ) -> None:
        self._inventory: BoardInventory = inventory
        self._ui: Path = ui
        super().__init__(request, client, server)  # answers the request before returning

    def do_GET(self) -> None:
        self._answer()

    def do_PUT(self) -> None:
        self._answer()

    def do_DELETE(self) -> None:
        self._answer()

    def _answer(self) -> None:
        try:
            match self._route():
                case Path() as file:
                    content_type: str = mimetypes.guess_type(file)[0] or "application/octet-stream"
                    self._send_bytes(HTTPStatus.OK, content_type, file.read_bytes())
                case body:
                    self._send(HTTPStatus.OK, body)
        except (_NotFoundError, UnknownBoardError) as exc:
            self._send(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except ValueError as exc:
            self._send(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except (UsbError, BoardStoreError) as exc:
            self._send(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})

    def _route(self) -> object:
        path: list[str] = [unquote(segment) for segment in urlsplit(self.path).path.strip("/").split("/")]
        match self.command, path:
            case "GET", ["ports"]:
                return [asdict(status) for status in self._inventory.ports()]
            case "GET", ["boards"]:
                return [_to_json(board) for board in self._inventory.boards()]
            case "GET", ["boards", serial, hub, port]:
                return _to_json(self._inventory.board(_board_id(serial, hub, port)))
            case "PUT", ["boards", serial, hub, port, "tags", tag]:
                board_id: BoardId = _board_id(serial, hub, port)
                self._inventory.add_tag(board_id, tag)
                return _to_json(self._inventory.board(board_id))
            case "DELETE", ["boards", serial, hub, port, "tags", tag]:
                self._inventory.remove_tag(_board_id(serial, hub, port), tag)
                return {}
            case "PUT", ["boards", serial, "name", name]:
                self._inventory.set_name(serial, name)
                return {}
            case "DELETE", ["boards", serial, "name"]:
                self._inventory.remove_name(serial)
                return {}
            case "GET", _:
                return self._ui_file("/".join(path) or "index.html")
            case _:
                raise _NotFoundError("no such resource")

    def _ui_file(self, name: str) -> Path:
        file: Path = (self._ui / name).resolve()
        if file.is_relative_to(self._ui) and file.is_file():
            return file
        if name == "index.html":
            raise _NotFoundError("the web UI is not built: run 'npm ci && npm run build' in web/")
        raise _NotFoundError("no such resource")

    def _send(self, status: HTTPStatus, body: object) -> None:
        self._send_bytes(status, "application/json", json.dumps(body).encode())

    def _send_bytes(self, status: HTTPStatus, content_type: str, data: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)


def _board_id(serial: str, hub: str, port: str) -> BoardId:
    return BoardId(serial, UsbPort(hub, int(port)))


def _to_json(board: Board) -> dict[str, object]:
    return {
        **asdict(board.id),
        "name": board.name,
        "model": board.model,
        "product": board.product,
        "tags": list(board.tags),
    }
