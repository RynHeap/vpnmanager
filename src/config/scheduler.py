from typing import TYPE_CHECKING

from src.scheduler import SchedulerConfig

from .utils import load_section

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import Any


def load_scheduler_config(config: Mapping[str, Any]) -> SchedulerConfig | None:
    try:
        section = load_section(config=config, key="scheduler")
        return SchedulerConfig.from_dict(config=section)
    except KeyError:
        return None
