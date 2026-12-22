from __future__ import annotations

from typing import TYPE_CHECKING

from .local.config import LocalProviderConfig
from .local.provider import LocalProvider
from .nordvpn.config import NordVpnProviderConfig
from .nordvpn.provider import NordVpnProvider

if TYPE_CHECKING:
    from src.config.config import GeneralConfig

    from .base import VpnConfigProvider


def get_vpn_config_provider(config: GeneralConfig) -> VpnConfigProvider:
    """Return a VpnConfigProvider for the given VPN source.

    Args:
        config: VPN configuration values used to retrieve provider credentials.
        provider: The VPN server source to connect through.

    Returns:
        A VpnConfigProvider instance configured for the requested provider.

    """
    if isinstance(config.provider, NordVpnProviderConfig):
        return NordVpnProvider(
            config=config.provider,
        )
    if isinstance(config.provider, LocalProviderConfig):
        return LocalProvider(
            config=config.provider,
        )

    raise NotImplementedError
