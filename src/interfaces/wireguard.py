from __future__ import annotations

from subprocess import CalledProcessError, run
from typing import TYPE_CHECKING

from src.exceptions import (
    WireguardInterfaceAlreadyExistsError,
    WireguardInterfaceBreakdownError,
    WireguardOperationNotPermittedError,
    WireguardUnknownError,
)

if TYPE_CHECKING:
    from pathlib import Path


class WireguardInterface:
    """Low-level interface for managing a WireGuard tunnel via wg-quick."""

    def __init__(self, config: Path) -> None:
        """Initialize the interface with a path to a WireGuard config file."""
        self._config = config

    def up(self) -> None:
        """Bring the WireGuard interface up.

        Raises:
            WireguardOperationNotPermittedError: Operation not permitted error.
            WireguardInterfaceAlreadyExistsError: Wireguard interface is already up.
            WireguardUnknownError: The error was unknown.

        """
        try:
            run(
                ["/usr/bin/wg-quick", "up", self._config],
                capture_output=True,
                text=True,
                check=True,
            )
        except CalledProcessError as err:
            if "Operation not permitted" in err.stderr:
                raise WireguardOperationNotPermittedError(
                    "While bringing interface up",
                ) from err
            if "already exists" in err.stderr:
                raise WireguardInterfaceAlreadyExistsError(
                    "While bringing interface up",
                ) from err
            raise WireguardUnknownError("While bringing interface up") from err

    def down(self) -> None:
        """Bring the WireGuard interface down."""
        try:
            run(
                ["/usr/bin/wg-quick", "down", self._config],
                capture_output=True,
                text=True,
                check=True,
            )
        except CalledProcessError as err:
            raise WireguardInterfaceBreakdownError from err
