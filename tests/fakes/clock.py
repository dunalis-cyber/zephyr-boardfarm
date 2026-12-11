class FakeClock:
    """Never waits. Raises the given exception instead of sleeping, if any."""

    def __init__(self, interrupt: BaseException | None = None) -> None:
        self.slept: list[float] = []
        self._interrupt: BaseException | None = interrupt

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        if self._interrupt is not None:
            raise self._interrupt
