# ---------------------------------------------------------------------
# IGetDiscoveryCustom
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import Parameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IGetDiscoveryCustom(BaseInterface):
    """Custom discovery script result."""

    instance = Parameter()
    managed_object = Parameter()
    returns = dict[str, Any]


class BaseGetDiscoveryCustom[Q: BaseProfile = BaseProfile](BaseScript[dict[str, Any], Q]):
    """Run a custom discovery script against a managed object.

    Result is a free-form dict with discovery data collected
    by the custom script.
    """

    def execute(self, *, instance: Any, managed_object: Any, **kwargs: Any) -> dict[str, Any]:
        return super().execute(instance=instance, managed_object=managed_object, **kwargs)

    interface = IGetDiscoveryCustom
