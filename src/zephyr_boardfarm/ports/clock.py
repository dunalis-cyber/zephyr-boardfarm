"""Time, as the domain needs it."""

from typing import Protocol


class Clock(Protocol):
    """Lets time pass."""

    def sleep(self, seconds: float) -> None:
        """Block the caller.

        Args:
            seconds: How long to block.
        """
        ...
