# ---------------------------------------------------------------------
# IGetDict interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IGetIfindexes(BaseInterface):
    """SNMP ifIndex of all interfaces."""

    returns = dict[str, Any]


class BaseGetIfindexes[Q: BaseProfile = BaseProfile](BaseScript[dict[str, Any], Q]):
    """Get the SNMP ifIndex of all interfaces.

    Result is a dict mapping interface names to their ifIndex.
    """

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        return super().execute(**kwargs)

    def execute_snmp(self, **kwargs: Any) -> dict[str, Any]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetIfindexes
