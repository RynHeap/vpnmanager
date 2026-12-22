from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum, auto
from functools import cached_property
from itertools import chain, filterfalse
from typing import TYPE_CHECKING, Protocol

from iso3166 import countries as iso3166_countries

from src.constants import BRICS, FIVE_EYES, NINE_EYES

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from typing import Any

    from iso3166 import Country


class FileSelectionMode(StrEnum):
    SEQUENTIAL = auto()
    RANDOM = auto()


class LocationSelectionMode(StrEnum):
    AUTO = auto()
    STATIC = auto()
    DYNAMIC = auto()


class LocationStrategy(Protocol):
    def __repr__(self) -> str: ...

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> LocationStrategy: ...


class AutoLocationStrategy:
    def __repr__(self) -> str:
        return LocationSelectionMode.AUTO

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> LocationStrategy:
        return cls()


@dataclass
class StaticLocationStrategy:
    country: Country
    max_latency_ms: int | None = None

    def __repr__(self) -> str:
        return LocationSelectionMode.STATIC

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> StaticLocationStrategy:
        return cls(
            country=iso3166_countries.get(config["country"]),
            max_latency_ms=config.get("max_latency_ms"),
        )


@dataclass
class DynamicLocationStrategy:
    countries: Sequence[Country] = field(default_factory=list)
    exclude_countries: Sequence[Country] = field(default_factory=list)
    max_latency_ms: int | None = None
    exclude_five_eyes: bool = False
    exclude_nine_eyes: bool = False
    exclude_brics: bool = False

    def __repr__(self) -> str:
        return LocationSelectionMode.DYNAMIC

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> DynamicLocationStrategy:
        return cls(
            countries=[iso3166_countries.get(c) for c in config.get("countries", [])],
            exclude_countries=[
                iso3166_countries.get(c) for c in config.get("exclude_countries", [])
            ],
            max_latency_ms=config.get("max_latency_ms"),
            exclude_five_eyes=config.get("exclude_five_eyes", False),
            exclude_nine_eyes=config.get("exclude_nine_eyes", False),
            exclude_brics=config.get("exclude_brics", False),
        )

    @cached_property
    def exclusion_list(self) -> frozenset[Country]:
        groups = [
            self.exclude_countries,
            BRICS if self.exclude_brics else [],
            FIVE_EYES if self.exclude_five_eyes else [],
            NINE_EYES if self.exclude_nine_eyes else [],
        ]
        return frozenset(chain.from_iterable(groups))

    def is_excluded(self, country: Country) -> bool:
        return country in self.exclusion_list

    def filter_countries(
        self,
        countries: Sequence[Country] | None = None,
    ) -> frozenset[Country]:
        return frozenset(
            filterfalse(
                self.is_excluded,
                countries or iso3166_countries,
            ),
        )
