"""Configuration loading and parsing utilities for VPN Manager."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Mapping

logger = logging.getLogger(__name__)


def load_param[T](config: Mapping[str, Any], key: str, type_: type[T]) -> T:
    """Fetch VPN Manager config parameter.

    Args:
        config: The configuration mapping to search.
        key: The key to look up.
        type_: The type of the parameter to look up.

    Returns:
        The parameter associated with the key.

    Raises:
        KeyError: If the parameter does not exist.
        TypeError: If the parameter has an unexpected type.

    """
    try:
        value = config[key]
    except KeyError as err:
        msg = f"Config does not provide required parameter '{key}'"
        raise KeyError(msg) from err
    if not isinstance(value, type_):
        msg = f"Config parameter '{key}' has unexpected type"
        raise TypeError(msg)

    return value


def load_section(config: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    """Fetch VPN Manager config sections such as NordVPN.

    Args:
        config: The configuration mapping to search.
        key: The key to look up.

    Returns:
        The section associated with the key.

    Raises:
        KeyError: If the section does not exist.
        TypeError: If the section has an unexpected type.

    """
    try:
        value = config[key]
    except KeyError as err:
        msg = f"Config does not provide required section '{key}'"
        raise KeyError(msg) from err
    if not isinstance(value, dict):
        msg = f"Config section '{key}' has unexpected type"
        raise TypeError(msg)

    return value


def load_provider_section(config: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    """Fetch VPN Manager specific provider.

    Args:
        config: The configuration mapping to search.
        key: The key to look up.

    Returns:
        The provider associated with the key.

    Raises:
        KeyError: If the provider does not exist.
        TypeError: If the provider has an unexpected type.

    """
    try:
        value = config["provider"][key]
    except KeyError as err:
        msg = f"Config does not provide required provider section '{key}'"
        raise KeyError(msg) from err
    if not isinstance(value, dict):
        msg = f"Provider section '{key}' has unexpected type"
        raise TypeError(msg)

    return value


def load_location_strategy_section(
    config: Mapping[str, Any],
    key: str,
) -> Mapping[str, Any]:
    try:
        value = config["location_strategy"][key]
    except KeyError as err:
        msg = f"Config does not provide required location strategy section '{key}'"
        raise KeyError(msg) from err
    if not isinstance(value, dict):
        msg = f"Location strategy '{key}' has unexpected type"
        raise TypeError(msg)

    return value
