# ---------------------------------------------------------------------
# IGetInterfaceStatusEx
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# NOC modules

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import DictListParameter, IntParameter, StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IfName


class GetInterfaceStatusEx(TypedDict, total=False):
    """Extended interface status.

    Attributes:
        interface: interface name
        admin_status: administratively enabled
        oper_status: operationally enabled
        full_duplex: full duplex mode
        last_change: seconds since the last status change
        in_speed: input speed in bps
        out_speed: output speed in bps
        bandwidth: configured bandwidth in bps
    """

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


class BaseGetInterfaceStatusEx[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetInterfaceStatusEx], Q]
):
    """Get extended interface status: admin/oper state, duplex,
    speed and last change time.

    Result is a list of interfaces (including port channels and SVIs)
    with extended status data.
    """

    def execute(
        self, *, interfaces: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusEx]:
        return super().execute(interfaces=interfaces, **kwargs)

    def execute_cli(
        self, *, interfaces: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusEx]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(
        self, *, interfaces: list[dict[str, Any]] | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusEx]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetInterfaceStatusEx
