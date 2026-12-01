# ---------------------------------------------------------------------
# IHasLocalUser
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import StringParameter


class IHasLocalUser(BaseInterface):
    username = StringParameter()
    returns = bool
