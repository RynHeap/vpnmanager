from __future__ import annotations

from enum import StrEnum, auto
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from ipaddress import IPv4Address


class VpnConnector(Protocol):
    """Establishes a VPN tunnel over the according VPN protocol."""

    def connect(self) -> IPv4Address:
        """Establish the connection to the VPN tunnel."""
        ...

    def disconnect(self) -> None:
        """Break down the connection from the VPN tunnel."""
        ...


class VpnTechnology(StrEnum):
    """The list of available technologies for establishing a VPN tunnel."""

    WIREGUARD = auto()
    OPENVPN = auto()
