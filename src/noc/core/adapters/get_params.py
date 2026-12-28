# ---------------------------------------------------------------------
# IGetDict interface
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


class IGetDict(BaseInterface):
    """Free-form dict of device data."""

    returns = dict[str, Any]


class BaseGetDict[Q: BaseProfile = BaseProfile](BaseScript[dict[str, Any], Q]):
    """Get a free-form dict of device data.

    Result is an unstructured dict with device-specific keys and values.
    """

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> dict[str, Any]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetDict
