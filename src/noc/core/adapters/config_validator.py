# ---------------------------------------------------------------------
# IConfigValidator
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


class IConfigValidator(BaseInterface):
    """Configuration validation result."""

    managed_object = InstanceOfParameter("ManagedObject")
    config = StringParameter()
    returns = list[str]


class BaseConfigValidator[Q: BaseProfile = BaseProfile](BaseScript[list[str], Q]):
    """Base class for config_validator scripts"""

    def execute(self, *, managed_object: Any, config: str, **kwargs: Any) -> list[str]:
        return super().execute(managed_object=managed_object, config=config, **kwargs)

    interface = IConfigValidator
