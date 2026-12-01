# ----------------------------------------------------------------------
# IGetInterfaceProperties interface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import BooleanParameter, InterfaceNameParameter
from .types import MAC, IfName


class GetInterfaceProperties(TypedDict, total=False):
    interface: Required[IfName]
    ifindex: NotRequired[int]
    admin_status: NotRequired[bool]
    oper_status: NotRequired[bool]
    mac: NotRequired[MAC]


class IGetInterfaceProperties(BaseInterface):
    interface = InterfaceNameParameter(required=False)
    enable_ifindex = BooleanParameter(default=False)
    enable_interface_mac = BooleanParameter(default=False)
    enable_admin_status = BooleanParameter(default=False)
    enable_oper_status = BooleanParameter(default=False)
    returns = list[GetInterfaceProperties]
