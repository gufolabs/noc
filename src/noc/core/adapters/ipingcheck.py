# ---------------------------------------------------------------------
# IPingCheck
# SAE service to check address availability
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import IPParameter, ListOfParameter, StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP


class PingCheckItem(TypedDict):
    """Ping check result for an address.

    Attributes:
        ip: checked address
        status: address is reachable
    """

    ip: Required[IP]
    status: Required[bool]


class IPingCheck(BaseInterface):
    """Address reachability check (ping)."""

    activator_name = StringParameter()
    addresses = ListOfParameter(IPParameter())
    returns = list[PingCheckItem]


class BasePingCheck[Q: BaseProfile = BaseProfile](BaseScript[list[PingCheckItem], Q]):
    """Check reachability of a list of addresses (ping).

    Result is a list of addresses with their reachability status.
    """

    def execute(
        self, *, activator_name: str, addresses: list[str], **kwargs: Any
    ) -> list[PingCheckItem]:
        return super().execute(activator_name=activator_name, addresses=addresses, **kwargs)

    interface = IPingCheck
