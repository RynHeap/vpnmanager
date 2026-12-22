from pathlib import Path

from src import GeneralConfig, VpnClient

if __name__ == "__main__":
    config = GeneralConfig.from_file(path=Path("config.toml"))
    client = VpnClient(config=config)
    client.run()
