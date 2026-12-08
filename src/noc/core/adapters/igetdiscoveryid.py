# ---------------------------------------------------------------------
# IGetDiscoveryID
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Convert
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP, MAC


class GetDiscoveryIDChassisMac(TypedDict, total=False):
    """Chassis MAC address range.

    Attributes:
        first_chassis_mac: first (lowest) chassis MAC address
        last_chassis_mac: last (highest) chassis MAC address
    """

    first_chassis_mac: NotRequired[MAC]
    last_chassis_mac: NotRequired[MAC]


class GetDiscoveryID(TypedDict, total=False):
    """Device discovery identifiers.

    Attributes:
        chassis_mac: list of chassis MAC address ranges
        hostname: device hostname
        router_id: device router ID (IP)
    """

    chassis_mac: NotRequired[Annotated[list[GetDiscoveryIDChassisMac], Convert()]]
    hostname: NotRequired[str]
    router_id: NotRequired[IP]


class IGetDiscoveryID(BaseInterface):
    """Device discovery identifiers."""

    returns = GetDiscoveryID


class BaseGetDiscoveryID[Q: BaseProfile = BaseProfile](BaseScript[GetDiscoveryID, Q]):
    """Get device discovery identifiers.

    Result contains the chassis MAC ranges, hostname and router ID.
    Used to identify the device during discovery.
    """

    def execute(self, **kwargs: Any) -> GetDiscoveryID:
        return super().execute(**kwargs)

    interface = IGetDiscoveryID
