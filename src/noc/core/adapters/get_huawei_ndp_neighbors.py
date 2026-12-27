# ---------------------------------------------------------------------
# IGetHuaweiNDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName


class GetHuaweiNDPNeighborsNeighbors(TypedDict):
    """Huawei NDP neighbor record.

    Attributes:
        chassis_mac: neighbor chassis MAC address
        name: neighbor name
        interface: neighbor interface
    """

    chassis_mac: Required[MAC]
    name: Required[str]
    interface: Required[str]


class GetHuaweiNDPNeighbors(TypedDict):
    """Huawei NDP neighbors for a local interface.

    Attributes:
        local_interface: local interface
        neighbors: list of neighbor records
    """

    local_interface: Required[IfName]
    neighbors: Required[list[GetHuaweiNDPNeighborsNeighbors]]


class IGetHuaweiNDPNeighbors(BaseInterface):
    """
    Huawei NDP neighbors interface
    """

    returns = list[GetHuaweiNDPNeighbors]


class BaseGetHuaweiNDPNeighbors[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetHuaweiNDPNeighbors], Q]
):
    """Get Huawei NDP (Network Discovery Protocol) neighbors.

    Result is a list of local interfaces with their NDP neighbors.
    Discovery uses the result to build physical topology links.
    """

    def execute(self, **kwargs: Any) -> list[GetHuaweiNDPNeighbors]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetHuaweiNDPNeighbors]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetHuaweiNDPNeighbors
