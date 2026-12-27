# ---------------------------------------------------------------------
# IGetLicense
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


class IGetLicense(BaseInterface):
    """Device license information."""

    returns = dict[str, Any]


class BaseGetLicense[Q: BaseProfile = BaseProfile](BaseScript[dict[str, Any], Q]):
    """Get device license information.

    Result is a free-form dict of license features with their
    status and expiration data.
    """

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> dict[str, Any]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetLicense
