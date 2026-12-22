"""Configuration loading and parsing utilities for VPN Manager."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from src.providers.strategy import (
    AutoLocationStrategy,
    DynamicLocationStrategy,
    FileSelectionMode,
    LocationSelectionMode,
    LocationStrategy,
    StaticLocationStrategy,
)

from .utils import load_location_strategy_section, load_param

if TYPE_CHECKING:
    from collections.abc import Mapping


logger = logging.getLogger(__name__)


def load_location_selection_mode(
    config: Mapping[str, Any],
) -> LocationSelectionMode:
    try:
        strategy = load_param(config, "strategy", str)
        return LocationSelectionMode(strategy)
    except ValueError as err:
        raise ValueError("Config does not contain a valid ServerSelectionMode") from err


def load_file_selection_mode(
    config: Mapping[str, Any],
) -> FileSelectionMode:
    try:
        strategy = load_param(config, "strategy", str)
        return FileSelectionMode(strategy)
    except ValueError as err:
        raise ValueError("Config does not contain a valid FileSelectionMode") from err


def load_static_location_strategy_config(
    config: Mapping[str, Any],
) -> StaticLocationStrategy:
    try:
        section = load_location_strategy_section(config, "static")
        return StaticLocationStrategy.from_dict(config=section)
    except KeyError as err:
        raise ValueError(
            "StaticLocationStrategy config is invalid",
        ) from err


def load_dynamic_location_strategy_config(
    config: Mapping[str, Any],
) -> DynamicLocationStrategy:
    try:
        section = load_location_strategy_section(config, "dynamic")
        return DynamicLocationStrategy.from_dict(config=section)
    except KeyError as err:
        raise ValueError(
            "DynamicLocationStrategy config is invalid",
        ) from err


def load_location_strategy_config(
    strategy: LocationSelectionMode,
    config: Mapping[str, Any],
) -> LocationStrategy:
    match strategy:
        case LocationSelectionMode.STATIC:
            return load_static_location_strategy_config(config=config)
        case LocationSelectionMode.DYNAMIC:
            return load_dynamic_location_strategy_config(config=config)
        case LocationSelectionMode.AUTO:
            return AutoLocationStrategy()
