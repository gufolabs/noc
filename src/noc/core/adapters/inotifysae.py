# ---------------------------------------------------------------------
# INotifySAE interface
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


class INotifySAE(BaseInterface):
    """SAE notification payload."""

    event = StringParameter()
    returns = bool


class BaseNotifySAE[Q: BaseProfile = BaseProfile](BaseScript[bool, Q]):
    """Base class for notify_sae scripts"""

    def execute(self, *, event: str, **kwargs: Any) -> bool:
        return super().execute(event=event, **kwargs)

    interface = INotifySAE
