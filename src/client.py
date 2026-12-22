from __future__ import annotations

import logging
import signal
import sys
from time import sleep
from typing import TYPE_CHECKING

from src.backoff import ExponentialBackoff
from src.connectors.factory import get_vpn_connector
from src.exceptions import (
    ServerConfigFetchingError,
    VpnConnectionTimeoutError,
    WireguardInterfaceAlreadyExistsError,
    WireguardOperationNotPermittedError,
)
from src.keepalive import KeepaliveHandler
from src.scheduler import Scheduler

if TYPE_CHECKING:
    from src.config.config import GeneralConfig
    from src.connectors.base import VpnConnector

logger = logging.getLogger(__name__)


class VpnClient:
    """Handles VPN connector restarts and errors."""

    def __init__(self, config: GeneralConfig) -> None:
        self._config: GeneralConfig = config

        self._connector: VpnConnector = get_vpn_connector(config=self._config)
        self._scheduler: Scheduler | None = (
            Scheduler(config=self._config.scheduler) if self._config.scheduler else None
        )
        self._backoff = ExponentialBackoff()

        self._running: bool = True

    def restart(self) -> None:
        """Restart the VPN connector."""
        self._connected = False

    def stop(self, *_args: object) -> None:
        """Stop the VPN Manager."""
        logger.info("Stopping VPN manager")
        self._connector.disconnect()
        self._running = False
        self._connected = False

    def _interruptible_sleep(self, duration: int) -> None:
        if duration <= 1:
            sleep(duration)
        else:
            for _ in range(duration):
                if not self._running:
                    break
                sleep(1)

    def run(self) -> None:
        """Run the VPN connector in a loop while handling restarts and errors."""
        logger.info("Starting sequence with %r", self._connector)

        if self._scheduler:
            logger.info("Scheduler set with %r", self._scheduler)

        signal.signal(signal.SIGINT, self.stop)
        signal.signal(signal.SIGTERM, self.stop)

        while self._running:
            try:
                endpoint = self._connector.connect()
                keepalive = KeepaliveHandler(address=endpoint)
                keepalive.check()

                logger.info("Connected to %s", endpoint)
                self._connected = True

                while self._connected:
                    if self._scheduler and self._scheduler.is_due():
                        logger.info("%r reconnect triggered", self._scheduler)
                        self._scheduler.reset()
                        self._connector.disconnect()
                        break

                    keepalive.check()
                    sleep(0.2)
            except VpnConnectionTimeoutError:
                logger.error("Connection timedout")
                self._connector.disconnect()
                self._interruptible_sleep(self._backoff.delay())
            except ServerConfigFetchingError:
                logger.error("Failed to fetch server config")
                self._interruptible_sleep(self._backoff.delay())
            except WireguardInterfaceAlreadyExistsError:
                logger.error("Wireguard interface already exists")
                self._connector.disconnect()
            except WireguardOperationNotPermittedError:
                logger.error("Operation Not Permitted Error")
                sys.exit(1)
