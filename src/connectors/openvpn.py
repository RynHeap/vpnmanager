from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.providers.base import VpnConfigProvider


class OpenvpnConnector:
    """Connector for establishing VPN tunnels using the OpenVPN technology."""

    def __init__(self, provider: VpnConfigProvider) -> None:
        """Initialize the connector with a VPN config provider."""
        self._provider = provider

    def __repr__(self) -> str:
        """Return a string representation of the connector."""
        return f"OpenvpnConnector[provider={self._provider}]"

    def connect(self) -> None:
        """Establish an OpenVPN connection using the configured provider."""
