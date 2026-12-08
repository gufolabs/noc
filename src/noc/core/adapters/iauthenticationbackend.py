# ---------------------------------------------------------------------
# IAuthenticationBackend interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Instance
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IAuthenticationBackend(BaseInterface):
    """Authentication backend fields."""

    returns = Annotated[object, Instance("User")]


class BaseAuthenticationBackend[Q: BaseProfile = BaseProfile](BaseScript[object, Q]):
    """Base class for authentication_backend scripts"""

    def execute(self, **kwargs: Any) -> object:
        return super().execute(**kwargs)

    interface = IAuthenticationBackend
