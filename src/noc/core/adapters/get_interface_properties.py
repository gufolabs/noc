# ----------------------------------------------------------------------
# IGetInterfaceProperties interface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import BooleanParameter, InterfaceNameParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName


class GetInterfaceProperties(TypedDict, total=False):
    """Interface properties.

    Attributes:
        interface: interface name
        ifindex: SNMP ifIndex
        admin_status: administratively enabled
        oper_status: operationally enabled
        mac: interface MAC address
    """

    interface: Required[IfName]
    ifindex: NotRequired[int]
    admin_status: NotRequired[bool]
    oper_status: NotRequired[bool]
    mac: NotRequired[MAC]


class IGetInterfaceProperties(BaseInterface):
    """Interface properties."""

    interface = InterfaceNameParameter(required=False)
    enable_ifindex = BooleanParameter(default=False)
    enable_interface_mac = BooleanParameter(default=False)
    enable_admin_status = BooleanParameter(default=False)
    enable_oper_status = BooleanParameter(default=False)
    returns = list[GetInterfaceProperties]


class BaseGetInterfaceProperties[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetInterfaceProperties], Q]
):
    """Get interface properties (ifIndex, MAC, admin/oper status).

    Result is a list of interfaces with the requested properties.
    Supports "interface" filter and per-property enable flags.
    """

    def execute(
        self,
        *,
        interface: str | None = None,
        enable_ifindex: bool | None = None,
        enable_interface_mac: bool | None = None,
        enable_admin_status: bool | None = None,
        enable_oper_status: bool | None = None,
        **kwargs: Any,
    ) -> list[GetInterfaceProperties]:
        return super().execute(
            interface=interface,
            enable_ifindex=enable_ifindex,
            enable_interface_mac=enable_interface_mac,
            enable_admin_status=enable_admin_status,
            enable_oper_status=enable_oper_status,
            **kwargs,
        )

    def execute_snmp(
        self,
        *,
        interface: str | None = None,
        enable_ifindex: bool | None = None,
        enable_interface_mac: bool | None = None,
        enable_admin_status: bool | None = None,
        enable_oper_status: bool | None = None,
        **kwargs: Any,
    ) -> list[GetInterfaceProperties]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetInterfaceProperties
