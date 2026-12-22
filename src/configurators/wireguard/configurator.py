from configparser import ConfigParser
from ipaddress import IPv4Address, IPv4Network
from pathlib import Path

from src.constants import VPN_MANAGER_INTERFACE
from src.exceptions import InvalidWireguardConfigError

from .config import WireguardConfig


def load_wireguard_config(path: Path) -> WireguardConfig:
    parser = ConfigParser()
    parser.read(path)

    try:
        endpoint, port = parser["Peer"]["Endpoint"].split(":")

        return WireguardConfig(
            private_key=parser["Interface"]["PrivateKey"],
            public_key=parser["Peer"]["PublicKey"],
            endpoint=IPv4Address(endpoint),
            address=IPv4Network(parser["Interface"]["Address"]),
            port=int(port),
        )
    except ValueError as err:
        raise InvalidWireguardConfigError from err


def build_wireguard_config(config: WireguardConfig) -> Path:
    """Build wireguard .conf file and store it in /tmp."""
    parser = ConfigParser()
    parser["Interface"] = {
        "PrivateKey": config.private_key,
        "Address": str(config.address),
        "DNS": "1.1.1.1",
    }

    parser["Peer"] = {
        "PublicKey": config.public_key,
        "Endpoint": str(config.endpoint) + ":" + str(config.port),
        "AllowedIPs": "0.0.0.0/0",
    }

    with Path("/tmp/" + VPN_MANAGER_INTERFACE + ".conf").open(mode="w") as fp:
        parser.write(fp)
        return Path(fp.name)
