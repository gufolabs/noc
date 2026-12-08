# ---------------------------------------------------------------------
# IGetSNMPGet
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import OIDParameter, StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IGetSNMPGet(BaseInterface):
    """SNMP GET result."""

    oid = OIDParameter()
    community_suffix = StringParameter(required=False)
    returns = None | str


class BaseGetSNMPGet[Q: BaseProfile = BaseProfile](BaseScript[None | str, Q]):
    """Base class for get_snmp_get scripts"""

    def execute(
        self, *, oid: str, community_suffix: str | None = None, **kwargs: Any
    ) -> str | None:
        return super().execute(oid=oid, community_suffix=community_suffix, **kwargs)

    interface = IGetSNMPGet
