from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import TYPE_CHECKING

from src.config.strategies import (
    load_location_selection_mode,
    load_location_strategy_config,
)

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import Any

    from src.providers.strategy import (
        LocationStrategy,
    )


@dataclass
class NordVpnProviderConfig:
    access_token: str
    strategy: LocationStrategy

    @classmethod
    def from_dict(
        cls,
        config: Mapping[str, Any],
        section: Mapping[str, Any],
    ) -> NordVpnProviderConfig:
        strategy = load_location_selection_mode(config=section)
        return cls(
            access_token=section["access_token"],
            strategy=load_location_strategy_config(strategy=strategy, config=config),
        )


class NordVpnTechnology(IntEnum):
    WIREGUARD = 35
