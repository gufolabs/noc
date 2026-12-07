# ---------------------------------------------------------------------
# IGetObjectsStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import IntParameter, ListOfParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class GetObjectsStatusItem(TypedDict):
    """Object (by ID) up/down status.

    Attributes:
        object_id: NOC object ID
        status: operationally up (None if unknown)
    """

    object_id: Required[int]
    status: Required[bool | None]


class IGetObjectsStatus(BaseInterface):
    """Status of managed objects by NOC ID."""

    objects = ListOfParameter(element=IntParameter(), required=False)
    returns = list[GetObjectsStatusItem]


class BaseGetObjectsStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetObjectsStatusItem], Q]):
    """Get status of managed objects by their NOC IDs.

    Result is a list of object IDs with their operational status.
    Supports the "objects" (list of NOC object IDs) filter.
    """

    def execute(
        self, *, objects: list[Any] | None = None, **kwargs: Any
    ) -> list[GetObjectsStatusItem]:
        return super().execute(objects=objects, **kwargs)

    interface = IGetObjectsStatus
