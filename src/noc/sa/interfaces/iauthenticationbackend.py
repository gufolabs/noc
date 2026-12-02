# ---------------------------------------------------------------------
# IAuthenticationBackend interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Instance


class IAuthenticationBackend(BaseInterface):
    returns = Annotated[object, Instance("User")]
