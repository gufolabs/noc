# ---------------------------------------------------------------------
# IGetUDLDNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IfName


class UdldState(StrEnum):
    """UDLD neighbor states"""

    BIDIRECTIONAL = "BIDIRECTIONAL"


class GetUDLDNeighbors(TypedDict):
    local_device: Required[str]
    local_interface: Required[IfName]
    remote_device: Required[str]
    remote_interface: Required[str]
    state: Required[UdldState]


class IGetUDLDNeighbors(BaseInterface):
    returns = list[GetUDLDNeighbors]
