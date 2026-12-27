# ---------------------------------------------------------------------
# IGetDHCPBinding interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, DateTime, IPv4


class GetDHCPBindingItem(TypedDict):
    """DHCP binding (lease) record.

    Attributes:
        ip: leased IP address
        mac: client MAC address
        expiration: lease expiration time
        type: binding type (e.g. dynamic, manual, server)
    """

    ip: Required[IPv4]
    mac: Required[MAC]
    expiration: Required[DateTime]
    type: Required[str]


class IGetDHCPBinding(BaseInterface):
    """DHCP bindings."""

    returns = list[GetDHCPBindingItem]
    preview = "NOC.sa.managedobject.scripts.ShowDHCPBinding"


class BaseGetDHCPBinding[Q: BaseProfile = BaseProfile](BaseScript[list[GetDHCPBindingItem], Q]):
    """Get DHCP bindings (leases).

    Result is a list of active DHCP leases (IP, client MAC,
    expiration, type).
    """

    def execute(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetDHCPBinding
