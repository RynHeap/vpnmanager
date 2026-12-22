from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from src.config.strategies import load_file_selection_mode
from src.exceptions import InvalidProviderConfigError

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from typing import Any

    from src.providers.strategy import FileSelectionMode


@dataclass
class LocalProviderConfig:
    strategy: FileSelectionMode
    folder: Path | None = None
    files: Sequence[Path] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.folder and self.files:
            raise InvalidProviderConfigError(
                "LocalProviderConfig cannot contain a folder and files",
            )
        if not self.folder and not self.files:
            raise InvalidProviderConfigError(
                "LocalProviderConfig must contain either a folder or files",
            )

        if self.folder and not self.folder.is_dir():
            raise InvalidProviderConfigError(
                "LocalProviderConfig folder must be a folder",
            )
        if self.folder and len(list(self.folder.iterdir())) == 0:
            raise InvalidProviderConfigError(
                "LocalProviderConfig folder cannot be empty",
            )

        if self.files:
            for file in self.files:
                if not file.is_file():
                    raise InvalidProviderConfigError(
                        "LocalProviderConfig files must all be files",
                    )

    @classmethod
    def from_dict(cls, config: Mapping[str, Any]) -> LocalProviderConfig:
        return cls(
            folder=Path(config["folder"]) if config.get("folder") else None,
            files=[Path(file) for file in config.get("files") or []],
            strategy=load_file_selection_mode(config),
        )
