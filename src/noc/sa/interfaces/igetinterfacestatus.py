# ---------------------------------------------------------------------
# IGetInterfaceStatus
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import InterfaceNameParameter
from .types import IfName

#
# Returns a list of interfaces status (up/down),
# including port-channels and SVIs
#


class GetInterfaceStatusItem(TypedDict):
    interface: Required[IfName]
    status: Required[bool]


class IGetInterfaceStatus(BaseInterface):
    interface = InterfaceNameParameter(required=False)
    returns = list[GetInterfaceStatusItem]
    preview = "NOC.sa.managedobject.scripts.ShowInterfaceStatus"
