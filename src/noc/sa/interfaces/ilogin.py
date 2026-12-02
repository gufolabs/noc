# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults


class Login(TypedDict):
    result: Required[bool]
    message: Required[Annotated[str, defaults(message="")]]


class ILogin(BaseInterface):
    returns = Login
