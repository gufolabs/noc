# ---------------------------------------------------------------------
# IConfigFilter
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


class IConfigFilter(BaseInterface):
    """Running configuration output filter."""

    managed_object = InstanceOfParameter("ManagedObject")
    config = StringParameter()
    returns = str


class BaseConfigFilter[Q: BaseProfile = BaseProfile](BaseScript[str, Q]):
    """Base class for config_filter scripts"""

    def execute(self, *, managed_object: Any, config: str, **kwargs: Any) -> str:
        return super().execute(managed_object=managed_object, config=config, **kwargs)

    interface = IConfigFilter
