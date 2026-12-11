"""Boards of the farm and the tags describing them."""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from zephyr_boardfarm.domain.usb import UsbPort

NAME_MAX_LENGTH: Final[int] = 64
TAG_PATTERN: Final[re.Pattern[str]] = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")

# Zephyr board name by label of the disk the on-board probe exposes. Add boards once seen on real hardware.
MODELS: Final["Mapping[str, str]"] = {"DIS_H573II": "stm32h573i_dk"}


class UnknownBoardError(Exception):
    """A serial number and port matching no board, plugged in or tagged."""


class BoardStoreError(Exception):
    """Names and tags that cannot be read or saved."""


def check_name(name: str) -> None:
    """Reject a malformed board name.

    Args:
        name: Name to check: printable text, 64 characters at most, without spaces around.

    Raises:
        ValueError: If the name is malformed.

    Example:
        >>> check_name("Crypto bench 1")
        >>> check_name("")
        Traceback (most recent call last):
        ValueError: a board name must be 1 to 64 printable characters, without spaces around
    """
    if not name or len(name) > NAME_MAX_LENGTH or not name.isprintable() or name != name.strip():
        raise ValueError(f"a board name must be 1 to {NAME_MAX_LENGTH} printable characters, without spaces around")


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


def model_of(volume: str) -> str | None:
    """Name the model of a board from the disk its probe exposes.

    Args:
        volume: Label of the disk, empty when the probe has none, as an external probe.

    Returns:
        The Zephyr board name, the label itself when the board is not known yet, None without a label.

    Example:
        >>> model_of("DIS_H573II")
        'stm32h573i_dk'
        >>> model_of("SOME_BOARD")
        'SOME_BOARD'
        >>> model_of("") is None
        True
    """
    return MODELS.get(volume, volume) or None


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
        model: Model of the board, see ``model_of``. None when it is not detected or cannot be told.
        name: Name given to the board, None by default. Belongs to the serial number: the same on every port.
    """

    id: BoardId
    product: str | None
    tags: "Sequence[str]"
    model: str | None = None
    name: str | None = None
