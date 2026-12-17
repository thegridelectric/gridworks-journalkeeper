# A PseudoChannel is something that:
#   1. We store in the database as a channel
#   2. We store readings for (in the readings table)
#   3. Is not a DataChannel or a DerivedChannel defined in the hardware layout
#
# This includes things like price, weather, ShNode states, etc. Each one
# says what kind of thing it is (gw.channel.kind), and the row's
# channel_type is that kind.
#
# LayoutLitePersistor syncs the registered pseudo-channels with the database.
# Other persistors query the pseudo-channels from the database and store readings for them.

from collections.abc import Callable

from gjk.sema.enums import GwChannelKind
from gjk.sema.types import LayoutLite
from gjk.sema.types.old_versions.layout_lite_001 import LayoutLite001
from gjk.sema.types.old_versions.layout_lite_002 import LayoutLite002
from gjk.sema.types.old_versions.layout_lite_003 import LayoutLite003
from gjk.sema.types.old_versions.layout_lite_004 import LayoutLite004
from gjk.sema.types.old_versions.layout_lite_005 import LayoutLite005
from gjk.sema.types.old_versions.layout_lite_006 import LayoutLite006
from gjk.sema.types.old_versions.layout_lite_007 import LayoutLite007
from gjk.sema.types.old_versions.layout_lite_008 import LayoutLite008
from gjk.sema.types.old_versions.layout_lite_009 import LayoutLite009
from gjk.sema.types.old_versions.layout_lite_010 import LayoutLite010
from gjk.sema.types.old_versions.layout_lite_011 import LayoutLite011
from gjk.sema.types.old_versions.layout_lite_012 import LayoutLite012
from gjk.sema.types.old_versions.layout_lite_013 import LayoutLite013
from gjk.sema.types.old_versions.layout_lite_014 import LayoutLite014
from gjk.sema.types.old_versions.layout_lite_015 import LayoutLite015

# Every layout.lite version JK persists natively, split by channel
# projection: 001-006 are the historical SynthChannels-era versions
# (backfilled from the S3 archive); 007+ carry DerivedChannels instead.
type SynthEraLayout = (
    LayoutLite006
    | LayoutLite005
    | LayoutLite004
    | LayoutLite003
    | LayoutLite002
    | LayoutLite001
)
type DerivedEraLayout = (
    LayoutLite
    | LayoutLite015
    | LayoutLite014
    | LayoutLite013
    | LayoutLite012
    | LayoutLite011
    | LayoutLite010
    | LayoutLite009
    | LayoutLite008
    | LayoutLite007
)
type ModernLayout = DerivedEraLayout | SynthEraLayout
# The runtime forms, for isinstance.
DERIVED_ERA_LAYOUTS = (
    LayoutLite,
    LayoutLite015,
    LayoutLite014,
    LayoutLite013,
    LayoutLite012,
    LayoutLite011,
    LayoutLite010,
    LayoutLite009,
    LayoutLite008,
    LayoutLite007,
)
SYNTH_ERA_LAYOUTS = (
    LayoutLite006,
    LayoutLite005,
    LayoutLite004,
    LayoutLite003,
    LayoutLite002,
    LayoutLite001,
)
MODERN_LAYOUTS = DERIVED_ERA_LAYOUTS + SYNTH_ERA_LAYOUTS
# From 013 on a layout declares its StateMachines and stamps CreatedMs, and
# its scada sends gw.house.operating.status itself.
type DeclaredMachinesLayout = LayoutLite | LayoutLite015 | LayoutLite014 | LayoutLite013
DECLARED_MACHINES_LAYOUTS = (LayoutLite, LayoutLite015, LayoutLite014, LayoutLite013)


def layout_created_ms(layout: ModernLayout) -> int:
    """The sender's clock on the layout: CreatedMs from 013, MessageCreatedMs before."""
    if isinstance(layout, DECLARED_MACHINES_LAYOUTS):
        return layout.created_ms
    return layout.message_created_ms


class PseudoChannel:
    def __init__(
        self,
        name: str,
        display_name: str,
        unit: str,
        unit_type: str,
        kind: GwChannelKind,
    ):
        self.name = name
        self.display_name = display_name
        self.unit = unit
        self.unit_type = unit_type
        self.kind = kind


type PseudoChannelFactory = Callable[[ModernLayout], list[PseudoChannel]]
_REGISTERED_CHANNEL_FACTORIES: list[PseudoChannelFactory] = []


def register_pseudo_channel_factory(factory: PseudoChannelFactory):
    _REGISTERED_CHANNEL_FACTORIES.append(factory)


def get_pseudo_channels(layout: ModernLayout):
    for f in _REGISTERED_CHANNEL_FACTORIES:
        yield from f(layout)
