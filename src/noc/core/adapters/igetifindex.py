# ---------------------------------------------------------------------
# IGetIfIndex - Get ifIndex by interface name
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceNameParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IGetIfIndex(BaseInterface):
    """SNMP ifIndex of an interface."""

    interface = InterfaceNameParameter()
    returns = int | None


class BaseGetIfIndex[Q: BaseProfile = BaseProfile](BaseScript[int | None, Q]):
    """Get the SNMP ifIndex of an interface.

    Result is the ifIndex (int) or None if the interface is not found.
    """

    def execute(self, *, interface: str) -> int | None:
        raise NotImplementedError

    interface = IGetIfIndex
