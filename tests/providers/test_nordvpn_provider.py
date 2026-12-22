from src.exceptions import ServerConfigFetchingError
from src.providers import NordVpnProvider, NordVpnProviderConfig
from src.providers.strategy import (
    AutoLocationStrategy,
)


def test_nordvpn_provider_with_invalid_access_token():
    config = NordVpnProviderConfig(
        access_token="aaaaa",
        strategy=AutoLocationStrategy,
    )

    try:
        provider = NordVpnProvider(
            config=config,
        )
        provider.fetch_wireguard_config()
        raise AssertionError
    except ServerConfigFetchingError:
        ...
