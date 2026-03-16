from datetime import datetime

from croniter import croniter

from densho_bato.schedulers.base import Scheduler


class Cron(Scheduler):
    """POSIX cron-expression based trigger."""

    def __init__(self, expression: str) -> None:
        if not croniter.is_valid(expression):
            raise ValueError(f"Invalid cron expression: {expression!r}")
        self._iter = croniter(expression, datetime.now())

    def next_trigger(self) -> datetime | None:
        return self._iter.get_next(datetime)
