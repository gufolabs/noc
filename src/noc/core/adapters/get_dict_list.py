# ---------------------------------------------------------------------
# IGetDictList interface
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


class IGetDictList(BaseInterface):
    """Free-form list of dicts of device data."""

    returns = list[dict[str, Any]]


class BaseGetDictList[Q: BaseProfile = BaseProfile](BaseScript[list[dict[str, Any]], Q]):
    """Get a free-form list of dicts of device data.

    Result is a list of unstructured dicts with device-specific
    keys and values.
    """

    def execute(self, **kwargs: Any) -> list[dict[str, Any]]:
        return super().execute(**kwargs)

    interface = IGetDictList
