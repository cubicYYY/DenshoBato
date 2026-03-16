from datetime import datetime, tzinfo

from croniter import croniter

from densho_bato.schedulers.base import Scheduler


class Cron(Scheduler):
    """POSIX cron-expression based trigger.

    Args:
        expression: A POSIX cron expression (e.g. ``*/5 * * * *``).
        tz: Optional timezone. When set, cron matching is evaluated in
            this timezone and the result is converted to local time.
            Accepts any ``datetime.tzinfo``, e.g. ``zoneinfo.ZoneInfo("Asia/Tokyo")``.
    """

    def __init__(self, expression: str, tz: tzinfo | None = None) -> None:
        if not croniter.is_valid(expression):
            raise ValueError(f"Invalid cron expression: {expression!r}")
        self._tz = tz
        if tz is not None:
            start = datetime.now(tz).replace(tzinfo=None)
        else:
            start = datetime.now()
        self._iter = croniter(expression, start)

    def next_trigger(self) -> datetime | None:
        dt = self._iter.get_next(datetime)
        if self._tz is not None:
            # dt is naive but represents wall-clock time in self._tz.
            # Attach the tz, convert to local, then strip tzinfo so the
            # service can compare with naive datetime.now().
            dt = dt.replace(tzinfo=self._tz).astimezone().replace(tzinfo=None)
        return dt
