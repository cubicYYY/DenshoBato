from abc import ABC, abstractmethod
from datetime import datetime


class Scheduler(ABC):
    """Base class for all trigger mechanisms."""

    @abstractmethod
    def next_trigger(self) -> datetime | None:
        """Return the next trigger time (naive local), or None if exhausted."""
        ...
