from __future__ import annotations

from collections import deque
from subprocess import CalledProcessError, run
from typing import TYPE_CHECKING

from numpy import mean

from src.exceptions import VpnConnectionTimeoutError, VpnKeepaliveError

if TYPE_CHECKING:
    from ipaddress import IPv4Address


class KeepaliveHandler:
    """Monitors an active VPN connection by periodically pinging the server."""

    MAX_TIMEOUTS = 10
    """Maximum consecutive timeouts before raising VpnConnectionTimeoutError."""

    def __init__(self, address: IPv4Address) -> None:
        """Initialize the handler with the VPN server address to monitor."""
        self._address = address
        self._avg = 0.0
        self._ping_list = deque(maxlen=10)
        self._timeouts = 0

    def _record_ping(self, result: float) -> None:
        """Record a ping result and update the rolling average."""
        self._ping_list.append(result)
        if len(self._ping_list) == self._ping_list.maxlen:
            self._avg = mean(self._ping_list)

    def check(self) -> None:
        """Ping the VPN server and check the connection is still alive.

        Increments the timeout counter on packet loss, and resets it on success.
        Once MAX_TIMEOUTS consecutive timeouts are reached, raises an error.

        Raises:
            VpnConnectionTimeoutError: Ping timed out or packet loss was detected.
            VpnKeepaliveError: An unexpected ping error occurred.

        """
        try:
            result = run(
                [
                    "/usr/bin/ping",
                    "-c",
                    "1",
                    str(self._address),
                    "-i",
                    "0.2",
                    "-W",
                    "0.2",
                    "-t",
                    "1",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            result = float(result.stdout.split("\n")[1].split(" ")[6].split("time=")[1])
            self._record_ping(result)
            self._timeouts = 0
        except (IndexError, ValueError) as err:
            raise VpnConnectionTimeoutError from err
        except CalledProcessError as err:
            if (
                "no answer yet for icmp_seq" in err.stdout
                or "100% packet loss" in err.stdout
            ):
                self._timeouts += 1
                if self._timeouts > self.MAX_TIMEOUTS:
                    raise VpnConnectionTimeoutError from err
            else:
                raise VpnKeepaliveError from err
