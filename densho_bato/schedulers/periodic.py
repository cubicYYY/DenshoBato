from datetime import datetime, timedelta

from densho_bato.schedulers.base import Scheduler


class Periodic(Scheduler):
    """Interval-based trigger."""

    def __init__(
        self,
        *,
        seconds: float = 0,
        minutes: float = 0,
        hours: float = 0,
    ) -> None:
        total_secs = seconds + minutes * 60 + hours * 3600
        self._interval = timedelta(seconds=total_secs)
        if self._interval.total_seconds() <= 0:
            raise ValueError("Interval must be positive")
        self._next: datetime | None = None

    def next_trigger(self) -> datetime | None:
        now = datetime.now()
        if self._next is None:
            self._next = now + self._interval
        else:
            self._next += self._interval
            # If we fell behind, skip to the next future tick
            if self._next <= now:
                skips = (now - self._next) // self._interval
                missed = int(skips)
                self._next += self._interval * (missed + 1)
        return self._next
