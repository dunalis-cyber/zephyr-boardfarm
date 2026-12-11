"""Boards of the farm and the tags describing them."""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Sequence

    from zephyr_boardfarm.domain.usb import UsbPort

TAG_PATTERN: Final[re.Pattern[str]] = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")


class UnknownBoardError(Exception):
    """A serial number and port matching no board, plugged in or tagged."""


class TagStoreError(Exception):
    """Tags that cannot be read or saved."""


def check_tag(tag: str) -> None:
    """Reject a malformed tag.

    Args:
        tag: Tag to check: letters, digits, ``_``, ``.`` and ``-``, 64 characters at most.

    Raises:
        ValueError: If the tag is malformed.

    Example:
        >>> check_tag("STSAFE-A120")
        >>> check_tag("STSAFE A120")
        Traceback (most recent call last):
        ValueError: invalid tag 'STSAFE A120', expected e.g. 'STSAFE-A120'
    """
    if not TAG_PATTERN.fullmatch(tag):
        raise ValueError(f"invalid tag {tag!r}, expected e.g. 'STSAFE-A120'")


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
        tags: What is known about the board on that port, in alphabetical order.
    """

    id: BoardId
    product: str | None
    tags: "Sequence[str]"
