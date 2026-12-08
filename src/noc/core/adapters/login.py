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


class Login(TypedDict):
    """Login (authentication) result.

    Attributes:
        result: authentication succeeded
        message: error message (if the authentication failed)
    """

    result: Required[bool]
    message: Required[Annotated[str, defaults(message="")]]


class ILogin(BaseInterface):
    """Device login (authentication) test."""

    returns = Login


class BaseLogin[Q: BaseProfile = BaseProfile](BaseScript[Login, Q]):
    """Test device login (authentication) with the given credentials.

    Result contains the success flag and, on failure, an error message.
    """

    def execute(self, **kwargs: Any) -> Login:
        return super().execute(**kwargs)

    interface = ILogin
