from __future__ import annotations

import logging
from ipaddress import IPv4Network
from random import choice
from typing import TYPE_CHECKING

import requests
from iso3166 import countries as iso3166_countries
from requests.auth import HTTPBasicAuth
from requests.exceptions import RequestException

from src.configurators.wireguard.config import WireguardConfig
from src.configurators.wireguard.configurator import build_wireguard_config
from src.exceptions import (
    FailedToFetchServerError,
    NordVpnPrivateKeyFetchingError,
    ServerConfigFetchingError,
)
from src.providers.strategy import (
    AutoLocationStrategy,
    DynamicLocationStrategy,
    StaticLocationStrategy,
)

from .config import NordVpnTechnology

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path
    from typing import Any

    from iso3166 import Country

    from src.configurators.openvpn.config import OpenvpnConfig

    from .config import NordVpnProviderConfig

logger = logging.getLogger(__name__)


class NordVpnProvider:
    """VPN configuration provider for NordVPN."""

    NORDVPN_API_ENDPOINT = "https://api.nordvpn.com/v1"

    def __init__(
        self,
        config: NordVpnProviderConfig,
    ) -> None:
        """Initialize the provider with a NordVPN access token."""
        self._config = config

    def __repr__(self) -> str:
        """Return a string representation of the provider."""
        return f"NordVpnProvider[strategy={self._config.strategy}]"

    def _fetch_private_key(self) -> str:
        """Fetch the NordLynx private key from the NordVPN credentials API.

        Raises:
            NordVpnPrivateKeyFetchingError: Failed to fetch or parse the private key.

        """
        try:
            response = requests.get(
                url="https://api.nordvpn.com/v1/users/services/credentials",
                auth=HTTPBasicAuth("token", self._config.access_token),
                timeout=10,
            )
            response.raise_for_status()
            return response.json()["nordlynx_private_key"]
        except (RequestException, KeyError) as err:
            raise NordVpnPrivateKeyFetchingError(
                "Failed to fetch NordVPN private key",
            ) from err

    def _fetch_country_list(self) -> Sequence[Mapping[str, Any]]:
        return requests.get(
            self.NORDVPN_API_ENDPOINT + "/servers/countries",
            timeout=10,
        ).json()

    def _fetch_country_list_as_iso3166(self) -> Sequence[Country]:
        countries = self._fetch_country_list()
        return [iso3166_countries.get(country["code"]) for country in countries]

    def _fetch_country_id_by_code(self, code: str) -> int | None:
        countries = self._fetch_country_list()
        return next(country["id"] for country in countries if country["code"] == code)

    def _get_metadata_value(
        self,
        metadata: Sequence[Mapping[str, str]],
        key: str,
    ) -> str:
        """Return the value for a given key from a sequence of name/value mappings."""
        return next(m["value"] for m in metadata if m["name"] == key)

    def _get_wireguard_metadata(
        self,
        metadata: Sequence[Mapping[str, Any]],
    ) -> Sequence[Mapping[str, str]]:
        """Extract WireGuard metadata from a server's technology list."""
        return next(
            m["metadata"] for m in metadata if m["id"] == NordVpnTechnology.WIREGUARD
        )

    def _fetch_server_with_auto_strategy(
        self,
        config: AutoLocationStrategy,
    ) -> Mapping[str, Any]:
        """Fetch recommended WireGuard servers from the NordVPN API."""
        return requests.get(
            url=self.NORDVPN_API_ENDPOINT + "/servers/recommendations",
            params={
                "filters[servers_technologies][identifier]": "wireguard_udp",
            },
            timeout=10,
        ).json()[0]

    def _fetch_server_with_static_strategy(
        self,
        config: StaticLocationStrategy,
    ) -> Mapping[str, Any]:
        country_id = self._fetch_country_id_by_code(code=config.country.alpha2)
        servers = requests.get(
            url=self.NORDVPN_API_ENDPOINT + "/servers",
            params={
                "filters[country_id]": country_id,
                "filters[servers_technologies][identifier]": "wireguard_udp",
            },
            timeout=10,
        ).json()
        return choice(servers)

    def _fetch_server_by_code(self, country: Country) -> Mapping[str, Any]:
        country_id = self._fetch_country_id_by_code(code=country.alpha2)
        servers = requests.get(
            url=self.NORDVPN_API_ENDPOINT + "/servers",
            params={
                "filters[country_id]": country_id,
                "filters[servers_technologies][identifier]": "wireguard_udp",
            },
            timeout=10,
        ).json()
        return choice(servers)

    def _fetch_server_with_dynamic_strategy(
        self,
        config: DynamicLocationStrategy,
    ) -> Mapping[str, Any]:
        countries = config.countries or list(
            config.filter_countries(
                countries=self._fetch_country_list_as_iso3166(),
            ),
        )
        country = choice(countries)
        return self._fetch_server_by_code(country=country)

    def _fetch_server_with_strategy(self) -> Mapping[str, Any]:
        if isinstance(self._config.strategy, StaticLocationStrategy):
            return self._fetch_server_with_static_strategy(
                config=self._config.strategy,
            )
        if isinstance(self._config.strategy, DynamicLocationStrategy):
            return self._fetch_server_with_dynamic_strategy(
                config=self._config.strategy,
            )
        if isinstance(self._config.strategy, AutoLocationStrategy):
            return self._fetch_server_with_auto_strategy(
                config=self._config.strategy,
            )

        raise NotImplementedError

    def _fetch_wireguard_server(self) -> WireguardConfig:
        """Fetch and assemble a WireGuard server configuration from NordVPN.

        Raises:
            ServerConfigFetchingError: Failed to fetch or parse the server config.

        """
        try:
            private_key = self._fetch_private_key()
            server = self._fetch_server_with_strategy()

            metadata = self._get_wireguard_metadata(server["technologies"])
            return WireguardConfig(
                public_key=self._get_metadata_value(
                    metadata=metadata,
                    key="public_key",
                ),
                private_key=private_key,
                address=IPv4Network("10.5.0.2/32"),
                endpoint=server["station"],
            )
        except (
            KeyError,
            IndexError,
            RequestException,
            NordVpnPrivateKeyFetchingError,
            StopIteration,
            FailedToFetchServerError,
        ) as err:
            raise ServerConfigFetchingError(
                "Failed to fetch Wireguard server config",
            ) from err

    def fetch_wireguard_config(self) -> tuple[WireguardConfig, Path]:
        """Fetch the WireGuard configuration and write it to a file."""
        config = self._fetch_wireguard_server()
        return config, build_wireguard_config(config=config)

    def fetch_openvpn_config(self) -> tuple[OpenvpnConfig, Path]:
        """Fetch the OpenVPN configuration and write it to a file."""
        raise NotImplementedError
