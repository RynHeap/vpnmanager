"""Configuration loading and parsing utilities for VPN Manager."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from tomllib import TOMLDecodeError, load
from typing import TYPE_CHECKING, Any

from src.exceptions import ConfigLoadError, InvalidConfigError

from .providers import load_provider_config, load_vpn_technology
from .scheduler import load_scheduler_config

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from src.connectors.base import VpnTechnology
    from src.providers.local.config import LocalProviderConfig
    from src.providers.nordvpn.config import NordVpnProviderConfig
    from src.scheduler import SchedulerConfig

logger = logging.getLogger(__name__)


@dataclass
class GeneralConfig:
    technology: VpnTechnology
    provider: NordVpnProviderConfig | LocalProviderConfig
    scheduler: SchedulerConfig | None

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> GeneralConfig:

        return cls(
            technology=load_vpn_technology(config=config),
            provider=load_provider_config(config=config),
            scheduler=load_scheduler_config(config=config),
        )

    @classmethod
    def from_file(cls, path: Path) -> GeneralConfig:
        config = load_config(path)
        return cls.from_dict(config=config)


def load_config(path: Path) -> Mapping[str, Any]:
    """Load the VPN Manager config."""
    try:
        with path.open("rb") as fp:
            return load(fp)
    except FileNotFoundError as err:
        raise ConfigLoadError("Config file not found") from err
    except TOMLDecodeError as err:
        raise InvalidConfigError("Invalid config file loaded") from err
