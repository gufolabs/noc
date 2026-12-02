# ---------------------------------------------------------------------
# IGetOAMStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import MAC, IfName


class OamCap(StrEnum):
    """OAM capabilities"""

    L = "L"
    R = "R"
    U = "U"
    V = "V"


class GetOAMStatusItem(TypedDict):
    interface: Required[IfName]
    remote_mac: Required[MAC]
    caps: Required[list[OamCap]]


class IGetOAMStatus(BaseInterface):
    returns = list[GetOAMStatusItem]
