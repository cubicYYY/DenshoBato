from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from densho_bato.schedulers import Cron, Custom, Daily, Now, Periodic, Weekdays


class TestNow:
    def test_fires_once(self):
        s = Now()
        t = s.next_trigger()
        assert t is not None
        assert abs((t - datetime.now()).total_seconds()) < 1

    def test_exhausted_after_fire(self):
        s = Now()
        s.next_trigger()
        assert s.next_trigger() is None


class TestPeriodic:
    def test_returns_future_time(self):
        s = Periodic(seconds=10)
        t = s.next_trigger()
        assert t is not None
        assert t > datetime.now()

    def test_interval_spacing(self):
        s = Periodic(seconds=5)
        t1 = s.next_trigger()
        t2 = s.next_trigger()
        delta = (t2 - t1).total_seconds()
        assert abs(delta - 5) < 0.1

    def test_minutes_and_hours(self):
        s = Periodic(minutes=1, hours=1)
        t = s.next_trigger()
        expected = datetime.now() + timedelta(minutes=1, hours=1)
        assert abs((t - expected).total_seconds()) < 1

    def test_rejects_zero_interval(self):
        try:
            Periodic(seconds=0)
            assert False, "Should raise ValueError"
        except ValueError:
            pass


class TestCron:
    def test_returns_future_time(self):
        s = Cron("* * * * *")  # every minute
        t = s.next_trigger()
        assert t is not None
        assert t > datetime.now()
        assert t.second == 0

    def test_successive_calls_advance(self):
        s = Cron("* * * * *")
        t1 = s.next_trigger()
        t2 = s.next_trigger()
        assert t2 > t1

    def test_invalid_expression(self):
        try:
            Cron("not a cron expr")
            assert False, "Should raise ValueError"
        except ValueError:
            pass

    def test_timezone_returns_future_local(self):
        tz = timezone(timedelta(hours=9))  # fixed UTC+9
        s = Cron("* * * * *", tz=tz)
        t = s.next_trigger()
        assert t is not None
        assert t > datetime.now()
        assert t.tzinfo is None  # result is naive local

    def test_timezone_matches_in_target_tz(self):
        tz = timezone(timedelta(hours=14))
        s = Cron("* * * * *", tz=tz)
        t = s.next_trigger()
        assert t is not None
        assert t > datetime.now()

    def test_timezone_successive_calls_advance(self):
        tz = timezone(timedelta(hours=-5))  # fixed UTC-5
        s = Cron("* * * * *", tz=tz)
        t1 = s.next_trigger()
        t2 = s.next_trigger()
        assert t2 > t1

    def test_timezone_with_zoneinfo(self):
        tz = ZoneInfo("Asia/Tokyo")
        s = Cron("* * * * *", tz=tz)
        t = s.next_trigger()
        assert t is not None
        assert t > datetime.now()


class TestDaily:
    def test_returns_correct_time_of_day(self):
        s = Daily(time="14:30:00")
        t = s.next_trigger()
        assert t.hour == 14
        assert t.minute == 30
        assert t.second == 0

    def test_returns_future(self):
        s = Daily(time="00:00:00")
        t = s.next_trigger()
        assert t > datetime.now()


class TestWeekdays:
    def test_returns_matching_day(self):
        # 0=Sun,1=Mon,...,6=Sat - request all days so it always matches
        s = Weekdays(days="0123456", time="12:00:00")
        t = s.next_trigger()
        assert t is not None
        assert t.hour == 12

    def test_skips_non_matching_days(self):
        now = datetime.now()
        # Python weekday: Mon=0..Sun=6 -> spec: Sun=0..Sat=6
        spec_today = (now.weekday() + 1) % 7
        # Pick a day that is NOT today (or tomorrow if time has passed)
        excluded = str(spec_today)
        days = "".join(str(d) for d in range(7) if str(d) != excluded)
        s = Weekdays(days=days, time="00:00:01")
        t = s.next_trigger()
        assert t is not None
        result_spec_day = (t.weekday() + 1) % 7
        assert result_spec_day != spec_today


class TestCustom:
    def test_delegates_to_callable(self):
        target = datetime(2099, 1, 1, 12, 0, 0)
        s = Custom(func=lambda: target)
        assert s.next_trigger() == target

    def test_none_means_exhausted(self):
        s = Custom(func=lambda: None)
        assert s.next_trigger() is None
