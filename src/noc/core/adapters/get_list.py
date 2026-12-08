# ---------------------------------------------------------------------
# IGetList interface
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


class IGetList(BaseInterface):
    """Free-form list of device data."""

    returns = list


class BaseGetList[Q: BaseProfile = BaseProfile](BaseScript[list, Q]):
    """Get a free-form list of device data.

    Result is an unstructured list with device-specific items.
    """

    def execute(self, **kwargs: Any) -> list:
        return super().execute(**kwargs)

    interface = IGetList
