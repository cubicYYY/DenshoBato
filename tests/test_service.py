import asyncio

import pytest

from densho_bato.dispatchers.base import Dispatcher
from densho_bato.schedulers import Now, Periodic
from densho_bato.service import Service


class MockDispatcher(Dispatcher):
    def __init__(self):
        self.calls: list[dict] = []

    def send(self, payload: dict) -> None:
        self.calls.append(payload)


class TestService:
    @pytest.mark.asyncio
    async def test_now_fires_once(self):
        svc = Service()
        d = MockDispatcher()
        svc.add_job(Now(), d, {"msg": "hello"})
        await svc.run()
        assert len(d.calls) == 1
        assert d.calls[0] == {"msg": "hello"}

    @pytest.mark.asyncio
    async def test_multiple_now_jobs(self):
        svc = Service()
        d1 = MockDispatcher()
        d2 = MockDispatcher()
        svc.add_job(Now(), d1, {"n": 1})
        svc.add_job(Now(), d2, {"n": 2})
        await svc.run()
        assert len(d1.calls) == 1
        assert len(d2.calls) == 1

    @pytest.mark.asyncio
    async def test_periodic_fires_multiple_times(self):
        svc = Service()
        d = MockDispatcher()
        svc.add_job(Periodic(seconds=0.05), d, {"tick": True})
        task = asyncio.create_task(svc.run())
        await asyncio.sleep(0.3)
        svc.stop()
        await task
        assert len(d.calls) >= 2

    @pytest.mark.asyncio
    async def test_stop_halts_service(self):
        svc = Service()
        d = MockDispatcher()
        svc.add_job(Periodic(seconds=0.01), d, {"x": 1})
        task = asyncio.create_task(svc.run())
        await asyncio.sleep(0.05)
        svc.stop()
        await task
        count_at_stop = len(d.calls)
        await asyncio.sleep(0.05)
        assert len(d.calls) == count_at_stop

    @pytest.mark.asyncio
    async def test_empty_service_returns(self):
        svc = Service()
        await svc.run()  # should return immediately
