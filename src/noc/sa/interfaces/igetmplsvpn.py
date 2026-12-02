# ---------------------------------------------------------------------
# IGetMPLSVPN interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Aliases, defaults
from noc.core.vpn import get_vpn_id

from .types import RD, IfName


class VpnType(StrEnum):
    """MPLS VPN table types"""

    TABLE = "table"
    BRIDGE = "bridge"
    VRF = "vrf"
    VLL = "vll"
    VPLS = "vpls"
    EVPN = "evpn"
    VXLAN = "vxlan"


class GetMPLSVPNItem(TypedDict, total=False):
    type: Required[
        Annotated[
            Annotated[
                VpnType, Aliases(**{"ip": "table", "VRF": "vrf", "VPLS": "vpls", "VLL": "vll"})
            ],
            defaults(type="table"),
        ]
    ]
    status: Required[Annotated[bool, defaults(status=True)]]
    name: Required[str]
    description: NotRequired[str]
    vpn_id: NotRequired[str]
    rd: NotRequired[RD]
    rt_export: NotRequired[list[RD]]
    rt_import: NotRequired[list[RD]]
    interfaces: Required[list[IfName]]


class IGetMPLSVPN(BaseInterface):
    returns = list[GetMPLSVPNItem]
    preview = "NOC.sa.managedobject.scripts.ShowMPLSVPN"

    def clean_result(self, result):
        """
        Inject vpn_id
        """
        result = super().clean_result(result)
        for vpn in result:
            vpn["vpn_id"] = get_vpn_id(vpn)
        return result

    def script_clean_result(self, __profile, /, result):
        """
        Inject vpn_id
        """
        result = super().script_clean_result(__profile, result)
        for vpn in result:
            vpn["vpn_id"] = get_vpn_id(vpn)
        return result
