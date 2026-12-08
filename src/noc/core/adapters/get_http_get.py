# ---------------------------------------------------------------------
# IGetHTTPGet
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


class IGetHTTPGet(BaseInterface):
    """HTTP GET response from the device."""

    url = StringParameter()
    returns = str


class BaseGetHTTPGet[Q: BaseProfile = BaseProfile](BaseScript[str, Q]):
    """Perform an HTTP GET request against the device.

    Result is the response body as a string.
    """

    def execute(self, *, url: str, **kwargs: Any) -> str:
        return super().execute(url=url, **kwargs)

    interface = IGetHTTPGet
