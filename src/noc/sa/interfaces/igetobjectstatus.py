# ---------------------------------------------------------------------
# IGetObjectStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface


class GetObjectStatusItem(TypedDict):
    name: Required[str]
    status: Required[bool]


class IGetObjectStatus(BaseInterface):
    returns = list[GetObjectStatusItem]
    preview = "NOC.sa.managedobject.scripts.ShowObjectStatus"
