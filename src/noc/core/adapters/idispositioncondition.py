# ---------------------------------------------------------------------
# IDispositionCondition
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InstanceOfParameter, StringParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IDispositionCondition(BaseInterface):
    """Event disposition condition evaluation."""

    rule_name = StringParameter()
    event = InstanceOfParameter("ActiveEvent")
    returns = bool


class BaseDispositionCondition[Q: BaseProfile = BaseProfile](BaseScript[bool, Q]):
    """Base class for disposition_condition scripts"""

    def execute(self, *, rule_name: str, event: Any, **kwargs: Any) -> bool:
        return super().execute(rule_name=rule_name, event=event, **kwargs)

    interface = IDispositionCondition
