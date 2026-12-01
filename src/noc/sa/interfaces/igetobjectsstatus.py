# ---------------------------------------------------------------------
# IGetObjectsStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import IntParameter, ListOfParameter


class GetObjectsStatusItem(TypedDict):
    object_id: Required[int]
    status: Required[bool | None]


class IGetObjectsStatus(BaseInterface):
    objects = ListOfParameter(element=IntParameter(), required=False)
    returns = list[GetObjectsStatusItem]
