from __future__ import annotations

from enum import StrEnum, auto
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path
    from typing import Any

    from src.configurators.openvpn.config import OpenvpnConfig
    from src.configurators.wireguard.config import WireguardConfig


class VpnProvider(StrEnum):
    """Enumeration of supported VPN providers."""

    NORDVPN = auto()
    LOCAL = auto()


class VpnConfigProvider(Protocol):
    """Protocol for VPN configuration providers."""

    def __repr__(self) -> str:
        """Return a string representation of the provider."""
        ...

    def _fetch_server_with_strategy(self) -> Mapping[str, Any] | Path: ...

    def fetch_wireguard_config(self) -> tuple[WireguardConfig, Path]:
        """Fetch the WireGuard configuration and its file path."""
        ...

    def fetch_openvpn_config(self) -> tuple[OpenvpnConfig, Path]:
        """Fetch the OpenVPN configuration and its file path."""
        ...
