from __future__ import annotations

import asyncio
import heapq
import logging
from dataclasses import dataclass, field
from datetime import datetime

from densho_bato.dispatchers.base import Dispatcher
from densho_bato.schedulers.base import Scheduler

logger = logging.getLogger("densho_bato.service")


@dataclass(order=True)
class _Job:
    next_time: datetime
    _seq: int = field(compare=True)
    scheduler: Scheduler = field(compare=False)
    dispatcher: Dispatcher = field(compare=False)
    payload: dict = field(compare=False)


class Service:
    """Notification service that ties schedulers to dispatchers."""

    def __init__(self) -> None:
        self._heap: list[_Job] = []
        self._seq = 0
        self._stop_event: asyncio.Event | None = None

    def add_job(
        self,
        scheduler: Scheduler,
        dispatcher: Dispatcher,
        payload: dict,
    ) -> None:
        next_time = scheduler.next_trigger()
        if next_time is not None:
            self._seq += 1
            heapq.heappush(
                self._heap,
                _Job(next_time, self._seq, scheduler, dispatcher, payload),
            )

    async def run(self) -> None:
        self._stop_event = asyncio.Event()
        loop = asyncio.get_running_loop()

        while self._heap and not self._stop_event.is_set():
            job = self._heap[0]
            now = datetime.now()
            delay = max(0.0, (job.next_time - now).total_seconds())

            if delay > 0:
                try:
                    await asyncio.wait_for(self._stop_event.wait(), timeout=delay)
                    break  # stop() was called
                except asyncio.TimeoutError:
                    pass  # delay elapsed

            heapq.heappop(self._heap)
            name = type(job.dispatcher).__name__
            logger.debug("Firing job -> %s with %s", name, job.payload)
            await loop.run_in_executor(None, job.dispatcher.send, job.payload)

            # Reschedule
            next_time = job.scheduler.next_trigger()
            if next_time is not None:
                self._seq += 1
                heapq.heappush(
                    self._heap,
                    _Job(
                        next_time,
                        self._seq,
                        job.scheduler,
                        job.dispatcher,
                        job.payload,
                    ),
                )

    def stop(self) -> None:
        if self._stop_event is not None:
            self._stop_event.set()

    def run_sync(self) -> None:
        """Convenience wrapper: run the service blocking in the current thread."""
        asyncio.run(self.run())
