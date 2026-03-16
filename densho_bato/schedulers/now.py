from datetime import datetime

from densho_bato.schedulers.base import Scheduler


class Now(Scheduler):
    """Immediate one-off trigger."""

    def __init__(self) -> None:
        self._fired = False

    def next_trigger(self) -> datetime | None:
        if self._fired:
            return None
        self._fired = True
        return datetime.now()
