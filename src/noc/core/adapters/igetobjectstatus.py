# ---------------------------------------------------------------------
# IGetObjectStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class GetObjectStatusItem(TypedDict):
    """Object up/down status.

    Attributes:
        name: object name
        status: operationally up
    """

    name: Required[str]
    status: Required[bool]


class IGetObjectStatus(BaseInterface):
    """Status of managed objects."""

    returns = list[GetObjectStatusItem]
    preview = "NOC.sa.managedobject.scripts.ShowObjectStatus"


class BaseGetObjectStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetObjectStatusItem], Q]):
    """Get status of managed objects.

    Result is a list of objects (e.g. interfaces) with their
    operational status.
    """

    def execute(self, **kwargs: Any) -> list[GetObjectStatusItem]:
        return super().execute(**kwargs)

    interface = IGetObjectStatus
