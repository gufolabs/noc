# ---------------------------------------------------------------------
# IGetMPLSVPN interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Aliases, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript
from noc.core.vpn import get_vpn_id

from .types import RD, IfName


class VpnType(StrEnum):
    """MPLS VPN table types.

    Attributes:
        TABLE: global IP table (default VRF)
        BRIDGE: bridging domain (BD)
        VRF: L3 VPN (VRF instance)
        VLL: virtual leased line (EVPL)
        VPLS: virtual private LAN service
        EVPN: Ethernet VPN
        VXLAN: VXLAN segment
    """

    TABLE = "table"
    BRIDGE = "bridge"
    VRF = "vrf"
    VLL = "vll"
    VPLS = "vpls"
    EVPN = "evpn"
    VXLAN = "vxlan"


class GetMPLSVPNItem(TypedDict, total=False):
    """MPLS VPN (forwarding instance) record.

    Attributes:
        type: VPN type (VpnType)
        status: enabled
        name: VPN/VRF name
        description: VPN description
        vpn_id: computed VPN identifier
        rd: Route Distinguisher
        rt_export: export Route Targets
        rt_import: import Route Targets
        interfaces: interfaces assigned to the VPN
    """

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


class IGetMPLSVPN(BaseInterface[list[GetMPLSVPNItem]]):
    """MPLS VPN records."""

    returns = list[GetMPLSVPNItem]
    preview = "NOC.sa.managedobject.scripts.ShowMPLSVPN"

    def _inject_vpn_id(self, result: list[GetMPLSVPNItem]) -> list[GetMPLSVPNItem]:
        """
        Inject vpn_id
        """
        for vpn in result:
            vpn["vpn_id"] = get_vpn_id(dict(vpn))
        return result

    def clean_result(self, result: Any) -> list[GetMPLSVPNItem]:
        return self._inject_vpn_id(super().clean_result(result))

    def script_clean_result(self, __profile: Any, /, result: Any) -> list[GetMPLSVPNItem]:
        return self._inject_vpn_id(super().script_clean_result(__profile, result))


class BaseGetMPLSVPN[Q: BaseProfile = BaseProfile](BaseScript[list[GetMPLSVPNItem], Q]):
    """Get MPLS VPN instances (VRFs, BDs, VPLS, EVPN, VXLAN).

    Result is a list of VPNs with RD/RT and member interfaces.
    Discovery syncs the Vpn CMDB from the result.
    """

    def execute(self, **kwargs: Any) -> list[GetMPLSVPNItem]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetMPLSVPNItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetMPLSVPNItem]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetMPLSVPN
