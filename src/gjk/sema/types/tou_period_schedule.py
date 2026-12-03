from typing import Literal
from gjk.sema.base import SemaType
from gjk.sema.enums import TouPeriod
from gjk.sema.types.gw_tou_window import GwTouWindow


class TouPeriodSchedule(SemaType):
    """Sema: https://schemas.electricity.works/types/tou.period.schedule/000"""

    period: TouPeriod
    utility_label: str
    windows: list[GwTouWindow]
    type_name: Literal["tou.period.schedule"] = "tou.period.schedule"
    version: Literal["000"] = "000"
