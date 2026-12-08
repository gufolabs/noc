# ---------------------------------------------------------------------
# IPeriodicTask interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import IntParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IPeriodicTask(BaseInterface):
    """Periodic task registration."""

    timeout = IntParameter(default=0)
    returns = bool


class BasePeriodicTask[Q: BaseProfile = BaseProfile](BaseScript[bool, Q]):
    """Base class for periodic_task scripts"""

    def execute(self, *, timeout: int | None = None, **kwargs: Any) -> bool:
        return super().execute(timeout=timeout, **kwargs)

    interface = IPeriodicTask
