# ---------------------------------------------------------------------
# IGetFQDN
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


class IGetFQDN(BaseInterface):
    """Device FQDN."""

    returns = str


class BaseGetFQDN[Q: BaseProfile = BaseProfile](BaseScript[str, Q]):
    """Get the device FQDN (Fully Qualified Domain Name).

    Result is the device FQDN as a string.
    """

    def execute(self, **kwargs: Any) -> str:
        return super().execute(**kwargs)

    interface = IGetFQDN
