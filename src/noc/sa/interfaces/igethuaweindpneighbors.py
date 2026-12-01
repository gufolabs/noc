# ---------------------------------------------------------------------
# IGetHuaweiNDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import MAC, IfName


class GetHuaweiNDPNeighborsNeighbors(TypedDict):
    chassis_mac: Required[MAC]
    name: Required[str]
    interface: Required[str]


class GetHuaweiNDPNeighbors(TypedDict):
    local_interface: Required[IfName]
    neighbors: Required[list[GetHuaweiNDPNeighborsNeighbors]]


class IGetHuaweiNDPNeighbors(BaseInterface):
    """
    Huawei NDP neighbors interface
    """

    returns = list[GetHuaweiNDPNeighbors]
