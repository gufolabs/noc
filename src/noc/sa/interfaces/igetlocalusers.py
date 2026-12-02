# ---------------------------------------------------------------------
# IGetUsers interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

#
# Commonly accepted classes are:
# superuser, operator
#
#

GetLocalUsersItem = TypedDict(
    "GetLocalUsersItem",
    {
        "username": Required[str],
        "class": Required[str],
        "is_active": Required[Annotated[bool, defaults(is_active=True)]],
    },
    total=False,
)


class IGetLocalUsers(BaseInterface):
    returns = list[GetLocalUsersItem]
    preview = "NOC.sa.managedobject.scripts.ShowLocalUsers"
