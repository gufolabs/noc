# ---------------------------------------------------------------------
# IGetInterfaceStatusEx
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# NOC modules

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import DictListParameter, IntParameter, StringParameter
from .types import IfName


class GetInterfaceStatusEx(TypedDict, total=False):
    interface: Required[IfName]
    admin_status: NotRequired[bool]
    oper_status: NotRequired[bool]
    full_duplex: NotRequired[bool]
    last_change: NotRequired[int]
    in_speed: NotRequired[int]
    out_speed: NotRequired[int]
    bandwidth: NotRequired[int]


class IGetInterfaceStatusEx(BaseInterface):
    """
    Returns extended interface status for all available interfaces
    including port channels and SVI
    """

    interfaces = DictListParameter(
        attrs={"interface": StringParameter(required=True), "ifindex": IntParameter()},
        required=False,
    )
    returns = list[GetInterfaceStatusEx]
    preview = "NOC.sa.managedobject.scripts.ShowInterfaceStatusEx"
