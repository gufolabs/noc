# ---------------------------------------------------------------------
# IGetUptime
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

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

    def execute(self) -> float | None:
        raise NotImplementedError

    interface = IGetUptime
