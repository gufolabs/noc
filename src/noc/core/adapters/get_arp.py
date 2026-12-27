# ---------------------------------------------------------------------
# IGetARP - interface to query ARP cache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceNameParameter, StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName, IPv4


class GetARPItem(TypedDict, total=False):
    """ARP cache entry.

    Attributes:
        ip: IP address
        mac: MAC address
        interface: interface the entry was learned on
    """

    ip: Required[IPv4]
    mac: NotRequired[MAC]
    interface: NotRequired[IfName]


class IGetARP(BaseInterface):
    """ARP cache."""

    vrf = StringParameter(required=False)
    interface = InterfaceNameParameter(required=False)
    returns = list[GetARPItem]
    preview = "NOC.sa.managedobject.scripts.ShowARP"


class BaseGetARP[Q: BaseProfile = BaseProfile](BaseScript[list[GetARPItem], Q]):
    """Get ARP (Address Resolution Protocol) cache.

    Result is a list of ARP entries (IP, MAC, interface).
    Supports "vrf" and "interface" filters.
    """

    def execute(
        self, *, vrf: str | None = None, interface: str | None = None, **kwargs: Any
    ) -> list[GetARPItem] | None:
        return super().execute(vrf=vrf, interface=interface, **kwargs)

    def execute_cli(
        self, *, vrf: str | None = None, interface: str | None = None, **kwargs: Any
    ) -> list[GetARPItem] | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(
        self, *, vrf: str | None = None, interface: str | None = None, **kwargs: Any
    ) -> list[GetARPItem] | None:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetARP
