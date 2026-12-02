# ---------------------------------------------------------------------
# IGetARP - interface to query ARP cache
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InterfaceNameParameter, StringParameter
from .types import MAC, IfName, IPv4


class GetARPItem(TypedDict, total=False):
    ip: Required[IPv4]
    mac: NotRequired[MAC]
    interface: NotRequired[IfName]


class IGetARP(BaseInterface):
    vrf = StringParameter(required=False)
    interface = InterfaceNameParameter(required=False)
    returns = list[GetARPItem]
    preview = "NOC.sa.managedobject.scripts.ShowARP"
