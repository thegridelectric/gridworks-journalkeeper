from typing import Literal
from gjk.sema.base import SemaType
from gjk.sema.enums import TouPeriod
from gjk.sema.property_format import PositiveFloat


class TouDeliveryPrice(SemaType):
    """Sema: https://schemas.electricity.works/types/tou.delivery.price/000"""

    season: str
    period: TouPeriod
    usd_per_mwh: PositiveFloat
    type_name: Literal["tou.delivery.price"] = "tou.delivery.price"
    version: Literal["000"] = "000"
