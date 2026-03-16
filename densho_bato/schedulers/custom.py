from collections.abc import Callable
from datetime import datetime, timedelta
from datetime import time as dtime

from densho_bato.schedulers.base import Scheduler


class Custom(Scheduler):
    """Trigger evaluated via a user-supplied callable.

    The callable should return the datetime of the next trigger, or None
    to indicate no more triggers.
    """

    def __init__(self, func: Callable[[], datetime | None]) -> None:
        self._func = func

    def next_trigger(self) -> datetime | None:
        return self._func()


class Daily(Scheduler):
    """Fires once every 24 hours at the specified local time."""

    def __init__(self, time: str) -> None:
        """time: 'HH:MM:SS'"""
        parts = time.split(":")
        self._time = dtime(int(parts[0]), int(parts[1]), int(parts[2]))

    def next_trigger(self) -> datetime | None:
        now = datetime.now()
        target = datetime.combine(now.date(), self._time)
        if target <= now:
            target += timedelta(days=1)
        return target


class Weekdays(Scheduler):
    """Fires at the specified time only on target days.

    Days use the convention: 0=Sun, 1=Mon, ..., 6=Sat.
    Pass days as a string of digits, e.g. '036' for Sun/Wed/Sat.
    """

    def __init__(self, days: str, time: str) -> None:
        self._days = {int(d) for d in days}
        parts = time.split(":")
        self._time = dtime(int(parts[0]), int(parts[1]), int(parts[2]))

    def next_trigger(self) -> datetime | None:
        now = datetime.now()
        candidate = datetime.combine(now.date(), self._time)
        if candidate <= now:
            candidate += timedelta(days=1)
        # Search up to 7 days forward for a matching day
        for _ in range(7):
            # Convert Python weekday (Mon=0..Sun=6) to spec (Sun=0..Sat=6)
            spec_day = (candidate.weekday() + 1) % 7
            if spec_day in self._days:
                return candidate
            candidate += timedelta(days=1)
        return None
