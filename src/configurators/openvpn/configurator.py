from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .config import OpenvpnConfig


def build_openvpn_config(config: OpenvpnConfig) -> Path:
    return Path(".")
