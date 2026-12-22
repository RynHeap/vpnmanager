from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ipaddress import IPv4Address, IPv4Network


@dataclass
class WireguardConfig:
    """Wireguard configuration file."""

    private_key: str
    public_key: str
    endpoint: IPv4Address
    address: IPv4Network
    port: int = 51820
