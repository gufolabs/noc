# ---------------------------------------------------------------------
# IGetUsers interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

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
    """Local user accounts."""

    returns = list[GetLocalUsersItem]
    preview = "NOC.sa.managedobject.scripts.ShowLocalUsers"


class BaseGetLocalUsers[Q: BaseProfile = BaseProfile](BaseScript[list[GetLocalUsersItem], Q]):
    """Get local (on-device) user accounts.

    Result is a list of local users with their privilege class
    (superuser, operator) and active state.
    """

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetLocalUsers
