import logging
from typing import ClassVar

from colorama import Fore, Style

from .client import VpnClient
from .config.config import GeneralConfig


class ColoredFormatter(logging.Formatter):
    LEVEL_COLORS: ClassVar[dict[int, str]] = {
        logging.DEBUG: Fore.BLUE,
        logging.INFO: Fore.CYAN,
        logging.WARNING: Fore.YELLOW,
        logging.ERROR: Fore.RED,
        logging.CRITICAL: Fore.MAGENTA,
    }

    def format(self, record: logging.LogRecord) -> str:
        level_color = self.LEVEL_COLORS.get(record.levelno, Fore.RESET)
        record.levelname = f"{level_color}{record.levelname}{Fore.RESET}"
        return super().format(record)


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

handler = logging.StreamHandler()
handler.setLevel(logging.DEBUG)

formatter = ColoredFormatter(
    f"[{Style.DIM}%(asctime)s{Style.NORMAL}] %(levelname)s ▸ %(message)s",
    datefmt="%m/%d/%Y %I:%M:%S %p",
)

handler.setFormatter(formatter)
logger.addHandler(handler)

logger.propagate = False


__all__ = [
    "GeneralConfig",
    "VpnClient",
    "logger",
]
