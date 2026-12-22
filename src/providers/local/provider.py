from __future__ import annotations

from pathlib import Path
from random import choice
from typing import TYPE_CHECKING

from src.configurators.wireguard.configurator import load_wireguard_config
from src.exceptions import LocalProviderEmptyFolderError
from src.providers.strategy import FileSelectionMode

if TYPE_CHECKING:
    from configurators.openvpn.config import OpenvpnConfig
    from configurators.wireguard.config import WireguardConfig

    from .config import LocalProviderConfig


class LocalProvider:
    def __init__(
        self,
        config: LocalProviderConfig,
    ) -> None:
        self._config = config
        self._configs = (
            sorted(config.folder.iterdir()) if config.folder else config.files
        )
        self._config_pos = 0

    def __repr__(self) -> str:
        return f"LocalProvider[{self._config.strategy}]"

    def _fetch_server_with_random_strategy(
        self,
    ) -> Path:
        return Path(choice(self._configs))

    def _fetch_server_with_sequential_strategy(
        self,
    ) -> Path:
        config = self._configs[self._config_pos % len(self._configs)]
        self._config_pos += 1
        return config

    def _fetch_server_with_strategy(
        self,
    ) -> Path:
        if self._config.strategy == FileSelectionMode.RANDOM:
            return self._fetch_server_with_random_strategy()
        if self._config.strategy == FileSelectionMode.SEQUENTIAL:
            return self._fetch_server_with_sequential_strategy()

        raise NotImplementedError

    def fetch_wireguard_config(self) -> tuple[WireguardConfig, Path]:
        try:
            path = self._fetch_server_with_strategy()
            return load_wireguard_config(path=path), path

        except IndexError as err:
            raise LocalProviderEmptyFolderError(
                "LocalProvider config folder must be populated",
            ) from err

    def fetch_openvpn_config(self) -> tuple[OpenvpnConfig, Path]:
        raise NotImplementedError
