"""Boards of the farm and the tags describing them."""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Mapping

    from zephyr_boardfarm.domain.usb import UsbPort

TAG_NAME_PATTERN: Final[re.Pattern[str]] = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")
TAG_VALUE_MAX_LENGTH: Final[int] = 256


class UnknownBoardError(Exception):
    """A serial number and port matching no board, plugged in or tagged."""


class TagStoreError(Exception):
    """Tags that cannot be read or saved."""


def check_tag(name: str, value: str) -> None:
    """Reject a malformed tag.

    Args:
        name: Tag name: lowercase letters, digits, ``_``, ``.`` and ``-``, 64 characters at most.
        value: Tag value: printable text, possibly empty, 256 characters at most.

    Raises:
        ValueError: If the name or the value is malformed.

    Example:
        >>> check_tag("stsafe", "a120")
        >>> check_tag("ST SAFE", "")
        Traceback (most recent call last):
        ValueError: invalid tag name 'ST SAFE', expected e.g. 'stsafe'
    """
    if not TAG_NAME_PATTERN.fullmatch(name):
        raise ValueError(f"invalid tag name {name!r}, expected e.g. 'stsafe'")
    if len(value) > TAG_VALUE_MAX_LENGTH or not value.isprintable():
        raise ValueError(f"tag value must be printable and at most {TAG_VALUE_MAX_LENGTH} characters long")


@dataclass(frozen=True)
class BoardId:
    """A board at a given place. The same board on another port is another ``BoardId``.

    Attributes:
        serial: Serial number the debug probe reports over USB.
        port: Port the board is plugged into.
    """

    serial: str
    port: "UsbPort"

    def __str__(self) -> str:
        """Describe the board for messages."""
        return f"{self.serial!r} on hub {self.port.hub} port {self.port.number}"


@dataclass(frozen=True)
class Board:
    """A board plugged in, or tagged at a place where it is not detected at the moment.

    Attributes:
        id: Which board, and where.
        product: Product name of the probe, None when the board is not detected on that port.
        tags: What is known about the board on that port, by tag name.
    """

    id: BoardId
    product: str | None
    tags: "Mapping[str, str]"
