"""Time, from the system."""

import time
from typing import override

from zephyr_boardfarm.ports.clock import Clock


class SystemClock(Clock):
    """``Clock`` backed by the standard library."""

    @override
    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)
