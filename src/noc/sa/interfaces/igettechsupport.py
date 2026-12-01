# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface


class GetTechSupportItem(TypedDict):
    name: Required[str]
    section: Required[str]


class IGetTechSupport(BaseInterface):
    returns = list[GetTechSupportItem] | str
    preview = "NOC.sa.managedobject.scripts.TextPreview"
