# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    InterfaceNameParameter,
    MACAddressParameter,
    VLANIDParameter,
)
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, VLANID, IfName


class MacTableType(StrEnum):
    """MAC table entry types.

    Attributes:
        D: dynamic (learned)
        S: static
        C: system (CPU-generated)
    """

    D = "D"
    S = "S"
    C = "C"


class GetMACAddressTableItem(TypedDict):
    """MAC address table (CAM/forwarding database) entry.

    Attributes:
        vlan_id: VLAN the MAC was learned in
        mac: MAC address
        interfaces: list of interfaces the MAC was learned on
        type: entry type (MacTableType)
    """

    vlan_id: Required[VLANID]
    mac: Required[MAC]
    interfaces: Required[list[IfName]]
    type: Required[MacTableType]


class IGetMACAddressTable(BaseInterface):
    """MAC address table."""

    interface = InterfaceNameParameter(required=False)
    vlan = VLANIDParameter(required=False)
    mac = MACAddressParameter(required=False)
    returns = list[GetMACAddressTableItem]
    preview = "NOC.sa.managedobject.scripts.ShowMAC"


class BaseGetMACAddressTable[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetMACAddressTableItem], Q]
):
    """Get MAC address table (switching/forwarding database).

    Result is a list of MAC entries (VLAN, MAC, interfaces, type).
    Supports "interface", "vlan" and "mac" filters.
    """

    def execute(
        self,
        *,
        interface: str | None = None,
        vlan: int | None = None,
        mac: str | None = None,
        **kwargs: Any,
    ) -> list[GetMACAddressTableItem]:
        return super().execute(interface=interface, vlan=vlan, mac=mac, **kwargs)

    def execute_cli(
        self,
        *,
        interface: str | None = None,
        vlan: int | None = None,
        mac: str | None = None,
        **kwargs: Any,
    ) -> list[GetMACAddressTableItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(
        self,
        *,
        interface: str | None = None,
        vlan: int | None = None,
        mac: str | None = None,
        **kwargs: Any,
    ) -> list[GetMACAddressTableItem]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetMACAddressTable
