# ---------------------------------------------------------------------
# IGetChassisID
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import MACAddressParameter
from noc.core.interface.schema import Convert
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC


class GetChassisID(TypedDict, total=False):
    """Chassis (module) MAC address range.

    Attributes:
        first_chassis_mac: first (lowest) chassis MAC address
        last_chassis_mac: last (highest) chassis MAC address
    """

    first_chassis_mac: NotRequired[MAC]
    last_chassis_mac: NotRequired[MAC]


class IGetChassisID(BaseInterface):
    """Chassis MAC address ranges."""

    returns = Annotated[list[GetChassisID], Convert()]
    preview = "NOC.sa.managedobject.scripts.ShowChassisID"


# MACAddressParameter is re-exported: imported by adapters
__all__ = ["IGetChassisID", "MACAddressParameter"]


class BaseGetChassisID[Q: BaseProfile = BaseProfile](BaseScript[list[GetChassisID], Q]):
    """Get chassis (module) MAC address ranges.

    Result is a list of chassis MAC ranges (first/last).
    Used to identify the device by MAC and to build MAC-based
    topology.
    """

    def execute(self, **kwargs: Any) -> list[GetChassisID]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetChassisID]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetChassisID]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetChassisID
