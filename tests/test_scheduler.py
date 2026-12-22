from contextlib import suppress
from time import sleep

from src.exceptions import InvalidConfigError
from src.scheduler import Scheduler, SchedulerConfig, Timer


def test_scheduler():
    duration = 3600
    scheduler = Scheduler(
        timer=Timer(duration=duration),
    )
    assert scheduler._timer._duration == duration
    assert not scheduler.is_due()


def test_scheduler_when_due():
    timer = Timer(duration=2)
    scheduler = Scheduler(
        timer=timer,
    )
    sleep(timer._duration)
    assert scheduler.is_due()


def test_scheduler_with_config():
    config = SchedulerConfig(
        schedule="2s",
    )
    scheduler = Scheduler(
        config=config,
    )
    assert not scheduler.is_due()


def test_scheduler_with_config_when_due():
    config = SchedulerConfig(
        schedule="2s",
    )
    scheduler = Scheduler(
        config=config,
    )
    sleep(scheduler._timer._duration)
    assert scheduler.is_due()


def test_scheduler_config_with_str():
    config = SchedulerConfig(
        schedule="1s",
    )
    scheduler = Scheduler(
        config=config,
    )
    assert scheduler._timer._duration == 1
    assert not scheduler.is_due()

    config = SchedulerConfig(
        schedule="1m1s",
    )
    scheduler = Scheduler(
        config=config,
    )
    assert scheduler._timer._duration == 60 + 1
    assert not scheduler.is_due()

    config = SchedulerConfig(
        schedule="1h1m1s",
    )
    scheduler = Scheduler(
        config=config,
    )
    assert scheduler._timer._duration == 3600 + 60 + 1
    assert not scheduler.is_due()

    config = SchedulerConfig(
        schedule="1d1h1m1s",
    )
    scheduler = Scheduler(
        config=config,
    )
    assert scheduler._timer._duration == 86400 + 3600 + 60 + 1
    assert not scheduler.is_due()

    config = SchedulerConfig(
        schedule="1w1d1h1m1s",
    )
    scheduler = Scheduler(
        config=config,
    )
    assert scheduler._timer._duration == (86400 * 7) + 86400 + 3600 + 60 + 1
    assert not scheduler.is_due()


def test_scheduler_config_with_invalid_str():

    with suppress(InvalidConfigError):
        config = SchedulerConfig(
            schedule="0xdeadbeef",
        )
        Scheduler(
            config=config,
        )
        raise AssertionError
