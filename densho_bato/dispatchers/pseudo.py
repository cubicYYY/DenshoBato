import logging

from densho_bato.dispatchers.base import Dispatcher

logger = logging.getLogger("densho_bato.pseudo")


class PseudoDispatcher(Dispatcher):
    """Writes payload to a log file for debugging, testing, and auditing."""

    def __init__(self, level: int = logging.INFO) -> None:
        self._level = level

    def send(self, payload: dict) -> None:
        logger.log(self._level, "%s", payload)
