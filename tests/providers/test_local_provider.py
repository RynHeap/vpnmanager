from contextlib import suppress
from pathlib import Path
from shutil import rmtree

from src.exceptions import (
    InvalidProviderConfigError,
    InvalidWireguardConfigError,
    LocalProviderEmptyFolderError,
)
from src.providers import LocalProvider, LocalProviderConfig
from src.providers.strategy import FileSelectionMode


def test_local_provider_config_with_folder_as_file():

    with suppress(InvalidProviderConfigError):
        LocalProviderConfig(
            files=[Path(".")],
            strategy=FileSelectionMode.RANDOM,
        )
        raise AssertionError


def test_local_provider_config_with_file_and_strategy():

    config_path = Path("/tmp/test")
    Path.touch(config_path)

    with suppress(InvalidProviderConfigError):
        LocalProviderConfig(
            files=[Path(config_path)],
            strategy=FileSelectionMode.RANDOM,
        )


def test_local_provider_with_empty_config_folder():

    configs_path = Path("/tmp/configs")

    if Path.exists(configs_path):
        rmtree(configs_path)

    Path.mkdir(configs_path)

    with suppress(LocalProviderEmptyFolderError, InvalidProviderConfigError):
        config = LocalProviderConfig(
            folder=configs_path,
            strategy=FileSelectionMode.SEQUENTIAL,
        )
        provider = LocalProvider(
            config=config,
        )

        provider.fetch_wireguard_config()
        raise AssertionError


def test_local_provider_with_invalid_config_in_folder():

    configs_path = Path("/tmp/configs")

    if Path.exists(configs_path):
        rmtree(configs_path)

    Path.mkdir(configs_path)

    config_path = configs_path / "wg.conf"

    with config_path.open(mode="w") as fp:
        fp.write("""[Interface]
        PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        Address = NOTHING
        DNS = 1.1.1.1
        [Peer]
        PublicKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        Endpoint = :51820
        AllowedIPs = 0.0.0.0/0""")

    config = LocalProviderConfig(
        folder=configs_path,
        strategy=FileSelectionMode.SEQUENTIAL,
    )
    provider = LocalProvider(
        config=config,
    )

    try:
        provider.fetch_wireguard_config()
        raise AssertionError
    except InvalidWireguardConfigError:
        ...


def test_local_provider_with_invalid_wireguard_config_file():

    config_path = Path("/tmp/config.conf")

    with config_path.open(mode="w") as fp:
        fp.write("""[Interface]
        PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        Address = NOTHING
        DNS = 1.1.1.1
        [Peer]
        PublicKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        Endpoint = :51820
        AllowedIPs = 0.0.0.0/0""")

    config = LocalProviderConfig(
        files=[config_path],
        strategy=FileSelectionMode.RANDOM,
    )
    provider = LocalProvider(
        config=config,
    )

    try:
        provider.fetch_wireguard_config()
        raise AssertionError
    except InvalidWireguardConfigError:
        ...


def test_local_provider_with_wireguard_config_file():

    config_path = Path("/tmp/config.conf")

    with config_path.open(mode="w") as fp:
        fp.write("""[Interface]
        PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        Address = 192.168.1.10
        DNS = 1.1.1.1
        [Peer]
        PublicKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        Endpoint = 1.1.1.1:51820
        AllowedIPs = 0.0.0.0/0""")

    config = LocalProviderConfig(
        files=[config_path],
        strategy=FileSelectionMode.RANDOM,
    )
    provider = LocalProvider(
        config=config,
    )

    provider.fetch_wireguard_config()


def test_local_provider_with_sequential_strategy():

    paths = [
        Path(x)
        for x in ["/tmp/1-config.conf", "/tmp/2-config.conf", "/tmp/3-config.conf"]
    ]

    for path in paths:
        with path.open(mode="w") as fp:
            fp.write("""[Interface]
            PrivateKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            Address = 192.168.1.10
            DNS = 1.1.1.1
            [Peer]
            PublicKey = AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            Endpoint = 1.1.1.1:51820
            AllowedIPs = 0.0.0.0/0""")

    config = LocalProviderConfig(
        files=paths,
        strategy=FileSelectionMode.SEQUENTIAL,
    )
    provider = LocalProvider(
        config=config,
    )

    for _ in range(25):
        assert provider.fetch_wireguard_config()[1] == paths[0]
        assert provider.fetch_wireguard_config()[1] == paths[1]
        assert provider.fetch_wireguard_config()[1] == paths[2]
