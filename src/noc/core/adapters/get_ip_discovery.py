# ---------------------------------------------------------------------
# IGetIPDiscovery - interface to query ip discovery info
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP, MAC, RD, IfName


class Afi(StrEnum):
    """Address family ("4"/"6").

    Attributes:
        IPV4: IPv4
        IPV6: IPv6
    """

    IPV4 = "4"
    IPV6 = "6"


class GetIPDiscoveryItemItem(TypedDict, total=False):
    """Address discovered on a client/CPE.

    Attributes:
        ip: IP address
        afi: address family (Afi)
        mac: client MAC address
        interface: interface the address was discovered on
    """

    ip: Required[IP]
    afi: Required[Afi]
    mac: NotRequired[MAC]
    interface: NotRequired[IfName]


class GetIPDiscoveryItem(TypedDict, total=False):
    """IP discovery record for a client/VRF.

    Attributes:
        name: client (CPE) name
        rd: Route Distinguisher of the client VRF
        vpn_id: VPN instance ID
        addresses: list of discovered addresses
    """

    name: Required[str]
    rd: NotRequired[RD]
    vpn_id: NotRequired[str]
    addresses: Required[list[GetIPDiscoveryItemItem]]


class IGetIPDiscovery(BaseInterface):
    """IP address discovery."""

    returns = list[GetIPDiscoveryItem]


class BaseGetIPDiscovery[Q: BaseProfile = BaseProfile](BaseScript[list[GetIPDiscoveryItem], Q]):
    """Get IP discovery data: client/CPE IP addresses observed by the device.

    Result is a list of clients with their discovered addresses
    (per VRF, per address family).
    """

    def execute(self, **kwargs: Any) -> list[GetIPDiscoveryItem]:
        return super().execute(**kwargs)

    interface = IGetIPDiscovery
