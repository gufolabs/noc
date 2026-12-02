# ---------------------------------------------------------------------
# IGetIPDiscovery - interface to query ip discovery info
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IP, MAC, RD, IfName


class Afi(StrEnum):
    """Address family ("4"/"6")"""

    IPV4 = "4"
    IPV6 = "6"


class GetIPDiscoveryItemItem(TypedDict, total=False):
    ip: Required[IP]
    afi: Required[Afi]
    mac: NotRequired[MAC]
    interface: NotRequired[IfName]


class GetIPDiscoveryItem(TypedDict, total=False):
    name: Required[str]
    rd: NotRequired[RD]
    vpn_id: NotRequired[str]
    addresses: Required[list[GetIPDiscoveryItemItem]]


class IGetIPDiscovery(BaseInterface):
    returns = list[GetIPDiscoveryItem]
