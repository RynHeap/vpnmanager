"""Configuration loading and parsing utilities for VPN Manager."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from src.connectors.base import VpnTechnology
from src.providers.base import VpnProvider
from src.providers.local.config import LocalProviderConfig
from src.providers.nordvpn.config import NordVpnProviderConfig

from .utils import load_param, load_provider_section, load_section

if TYPE_CHECKING:
    from collections.abc import Mapping

logger = logging.getLogger(__name__)


def load_vpn_provider(config: Mapping[str, Any]) -> VpnProvider:
    """Get VPN provider from the VPN Manager config.

    Args:
        config: The configuration mapping to search.

    Returns:
        The provider of where the VPN is from such as NordVPN or a Wireguard config file.

    Raises:
        ValueError: If the config does not provide a valid VpnProvider.

    """
    try:
        section = load_section(config, "config")
        provider = load_param(section, "provider", str)
        return VpnProvider(provider)
    except ValueError as err:
        raise ValueError("Config does not provide a valid VpnProvider") from err


def load_vpn_technology(config: Mapping[str, Any]) -> VpnTechnology:
    """Get VPN technology from the VPN Manager config.

    Args:
        config: The configuration mapping to search.

    Returns:
        The VPN technology to use such as Wireguard or OpenVPN.

    Raises:
        ValueError: If the config does not provide a valid VPN technology.

    """
    try:
        section = load_section(config, "config")
        technology = load_param(section, "technology", str)
        return VpnTechnology(technology)
    except ValueError as err:
        raise ValueError("Config does not contain a valid VPN technology") from err


def load_nordvpn_provider_config(config: Mapping[str, Any]) -> NordVpnProviderConfig:
    """Get the NordVPN access token from the VPN Manager config.

    Args:
        config: The configuration mapping to search.

    Returns:
        The NordVPN access token.

    Raises:
        ValueError: If the config does not provide a NordVPN access token.

    """
    try:
        section = load_provider_section(config, "nordvpn")
        return NordVpnProviderConfig.from_dict(config=config, section=section)
    except KeyError as err:
        raise ValueError(
            "NordVpnProvider config is invalid",
        ) from err


def load_local_provider_config(config: Mapping[str, Any]) -> LocalProviderConfig:
    try:
        section = load_provider_section(config, "local")
        return LocalProviderConfig.from_dict(config=section)
    except KeyError as err:
        raise ValueError(
            "LocalProvider config is invalid",
        ) from err


def load_provider_config(
    config: Mapping[str, Any],
) -> LocalProviderConfig | NordVpnProviderConfig:
    match load_vpn_provider(config=config):
        case VpnProvider.NORDVPN:
            return load_nordvpn_provider_config(config=config)
        case VpnProvider.LOCAL:
            return load_local_provider_config(config=config)
