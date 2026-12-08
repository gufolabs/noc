# ---------------------------------------------------------------------
# IHasLocalUser
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IHasLocalUser(BaseInterface):
    """Local user existence check."""

    username = StringParameter()
    returns = bool


class BaseHasLocalUser[Q: BaseProfile = BaseProfile](BaseScript[bool, Q]):
    """Base class for has_local_user scripts"""

    def execute(self, *, username: str, **kwargs: Any) -> bool:
        return super().execute(username=username, **kwargs)

    interface = IHasLocalUser
