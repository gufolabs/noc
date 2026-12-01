# ---------------------------------------------------------------------
# IGetDHCPBinding interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import MAC, DateTime, IPv4


class GetDHCPBindingItem(TypedDict):
    ip: Required[IPv4]
    mac: Required[MAC]
    expiration: Required[DateTime]
    type: Required[str]


class IGetDHCPBinding(BaseInterface):
    returns = list[GetDHCPBindingItem]
    preview = "NOC.sa.managedobject.scripts.ShowDHCPBinding"
