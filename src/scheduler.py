import itertools
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum, auto
from typing import TYPE_CHECKING

from dateparser import parse
from humanize import precisedelta

from src.exceptions import InvalidConfigError

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import Any


class ScheduleShortcut(StrEnum):
    HOURLY = auto()
    DAILY = auto()
    WEEKLY = auto()


def parse_duration(duration: str) -> int | None:
    shortcuts: Mapping[str, int] = {
        "s": 1,
        "m": 60,
        "h": 3600,
        "d": 86400,
        "w": 86400 * 7,
    }

    try:
        result = [list(g) for _, g in itertools.groupby(duration, str.isdigit)]
        return sum(
            int("".join(digits)) * shortcuts["".join(unit)]
            for digits, unit in itertools.batched(result, 2, strict=True)
        )
    except KeyError, ValueError:
        return None


class Timer:
    def __init__(self, duration: int) -> None:
        self._duration = duration
        self.rewind()

    def __repr__(self) -> str:
        return f"Timer[in='{precisedelta(self._duration)}']"

    def is_due(self) -> bool:
        return datetime.now().timestamp() >= self._start + self._duration

    def rewind(self) -> None:
        self._start = datetime.now().timestamp()

    def reset(self, duration: int) -> None:
        self._duration = duration
        self.rewind()


@dataclass
class SchedulerConfig:
    schedule: str

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> SchedulerConfig:
        return cls(schedule=config["when"])


class Scheduler:
    def __init__(
        self,
        config: SchedulerConfig | None = None,
        timer: Timer | None = None,
    ) -> None:
        self._config: SchedulerConfig | None = config or None

        if timer:
            self._timer = timer
        elif config:
            self._timer = Timer(duration=self._seconds_until(schedule=config.schedule))
        else:
            raise ValueError("Either a config or a timer must be provided")

    def __repr__(self) -> str:
        return f"Scheduler[after={self._timer}]"

    def is_due(self, date: datetime | None = None) -> bool:
        date = date or datetime.now()
        return self._timer.is_due()

    def reset(self) -> None:
        if self._config:
            self._timer.reset(duration=self._seconds_until(self._config.schedule))

    def _seconds_until_next_hour(self) -> int:
        now = datetime.now()
        new = (now + timedelta(hours=1)).replace(
            minute=0,
            second=0,
        )
        return int((new - now).total_seconds())

    def _seconds_until_next_day(self) -> int:
        now = datetime.now()
        new = (now + timedelta(days=1)).replace(
            hour=0,
            minute=0,
            second=0,
        )
        return int((new - now).total_seconds())

    def _seconds_until_next_week(self) -> int:
        now = datetime.now()
        new = (now + timedelta(days=(7 - now.weekday()))).replace(
            hour=0,
            minute=0,
            second=0,
        )
        return int((new - now).total_seconds())

    def _seconds_until_from_shortcut(self, schedule: str) -> int:
        match ScheduleShortcut(schedule):
            case ScheduleShortcut.HOURLY:
                return self._seconds_until_next_hour()
            case ScheduleShortcut.DAILY:
                return self._seconds_until_next_day()
            case ScheduleShortcut.WEEKLY:
                return self._seconds_until_next_week()

    def _seconds_until(self, schedule: str) -> int:

        if schedule in ScheduleShortcut:
            return self._seconds_until_from_shortcut(schedule)
        if duration := parse_duration(schedule):
            return duration
        if date := parse(schedule, settings={"PREFER_DATES_FROM": "future"}):
            return int((date - datetime.now()).total_seconds())

        raise InvalidConfigError(
            "Scheduler schedule is of invalid format",
        )
