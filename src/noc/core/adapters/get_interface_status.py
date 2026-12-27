# ---------------------------------------------------------------------
# IGetInterfaceStatus
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceNameParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IfName

#
# Returns a list of interfaces status (up/down),
# including port-channels and SVIs
#


class GetInterfaceStatusItem(TypedDict):
    """Interface up/down status.

    Attributes:
        interface: interface name
        status: operationally up
    """

    interface: Required[IfName]
    status: Required[bool]


class IGetInterfaceStatus(BaseInterface):
    """Interface up/down status."""

    interface = InterfaceNameParameter(required=False)
    returns = list[GetInterfaceStatusItem]
    preview = "NOC.sa.managedobject.scripts.ShowInterfaceStatus"


class BaseGetInterfaceStatus[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetInterfaceStatusItem], Q]
):
    """Get interface up/down status.

    Result is a list of interfaces with their operational status,
    including port channels and SVIs. Supports the "interface" filter.
    """

    def execute(
        self, *, interface: str | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusItem] | None:
        return super().execute(interface=interface, **kwargs)

    def execute_cli(
        self, *, interface: str | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusItem] | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(
        self, *, interface: str | None = None, **kwargs: Any
    ) -> list[GetInterfaceStatusItem] | None:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetInterfaceStatus
