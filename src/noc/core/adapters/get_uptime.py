# ---------------------------------------------------------------------
# IGetUptime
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


class IGetUptime(BaseInterface):
    """
    System uptime in seconds
    """

    returns = None | float


class BaseGetUptime[Q: BaseProfile = BaseProfile](BaseScript[None | float, Q]):
    """Base class for get_uptime scripts"""

    def execute(self, **kwargs: Any) -> float | None:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> float | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetUptime
