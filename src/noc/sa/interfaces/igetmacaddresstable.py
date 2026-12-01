# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InterfaceNameParameter, MACAddressParameter, VLANIDParameter
from .types import MAC, VLANID, IfName


class MacTableType(StrEnum):
    """MAC table entry types"""

    D = "D"
    S = "S"
    C = "C"


class GetMACAddressTableItem(TypedDict):
    vlan_id: Required[VLANID]
    mac: Required[MAC]
    interfaces: Required[list[IfName]]
    type: Required[MacTableType]


class IGetMACAddressTable(BaseInterface):
    interface = InterfaceNameParameter(required=False)
    vlan = VLANIDParameter(required=False)
    mac = MACAddressParameter(required=False)
    returns = list[GetMACAddressTableItem]
    preview = "NOC.sa.managedobject.scripts.ShowMAC"
