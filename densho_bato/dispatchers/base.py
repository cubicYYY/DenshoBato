from abc import ABC, abstractmethod


class Dispatcher(ABC):
    """Base class for all delivery channels."""

    @abstractmethod
    def send(self, payload: dict) -> None:
        """Deliver the notification payload."""
        ...
