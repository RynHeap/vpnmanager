from __future__ import annotations

from typing import TYPE_CHECKING

from src.providers.factory import get_vpn_config_provider

from .base import VpnTechnology
from .openvpn import OpenvpnConnector
from .wireguard import WireguardConnector

if TYPE_CHECKING:
    from src.config.config import GeneralConfig

    from .base import VpnConnector


def get_vpn_connector(config: GeneralConfig) -> VpnConnector:
    """Return a VpnConnector for the given technology and provider.

    Args:
        config: VPN configuration values passed to the config provider.
        technology: The VPN technology to use (WIREGUARD or OPENVPN).
        provider: The VPN server source to connect through.

    Returns:
        A WireguardConnector or OpenvpnConnector depending on the technology.

    """
    server_provider = get_vpn_config_provider(config=config)

    match config.technology:
        case VpnTechnology.WIREGUARD:
            return WireguardConnector(provider=server_provider)
        case VpnTechnology.OPENVPN:
            return OpenvpnConnector(provider=server_provider)
