# ---------------------------------------------------------------------
# Rotek.BT.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ilogin import BaseLogin, Login

from .profile import RotekBTProfile


class Script(BaseLogin[RotekBTProfile]):
    """
    Try to log in
    """

    name = "Rotek.BT.login"
    requires = []

    def execute(self) -> Login:
        return {"result": True, "message": ""}
