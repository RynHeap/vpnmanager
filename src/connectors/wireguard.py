from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from src.interfaces.wireguard import WireguardInterface

if TYPE_CHECKING:
    from ipaddress import IPv4Address

    from src.providers.base import VpnConfigProvider

logger = logging.getLogger(__name__)


class WireguardConnector:
    """The interface for managing a Wireguard VPN tunnel."""

    def __init__(self, provider: VpnConfigProvider) -> None:
        """Initialize the connector with a VPN config provider."""
        self._provider = provider
        self._interface: WireguardInterface | None = None

    def __repr__(self) -> str:
        """Return the name of the connector."""
        return f"WireguardConnector[provider={self._provider}]"

    def connect(self) -> IPv4Address:
        """Establish a VPN tunnel over the Wireguard server.

        Returns:
            The IPv4 address of the Wireguard server.

        Raises:
            WireguardOperationNotPermittedError: Operation not permitted error.
            WireguardInterfaceAlreadyExistsError: Wireguard interface is already up.
            WireguardUnknownError: The error was unknown.

        """
        config, path = self._provider.fetch_wireguard_config()

        self._interface = WireguardInterface(config=path)
        logger.info("Connecting to %s", config.endpoint)
        self._interface.up()
        return config.endpoint

    def disconnect(self) -> None:
        """Gracefully close the VPN tunnel."""
        if self._interface:
            self._interface.down()
