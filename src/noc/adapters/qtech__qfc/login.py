# ---------------------------------------------------------------------
# Qtech.QFC.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ilogin import BaseLogin, Login

from .profile import QtechQFCProfile


class Script(BaseLogin[QtechQFCProfile]):
    """
    Try to log in
    """

    name = "Qtech.QFC.login"
    requires = []

    def execute(self) -> Login:
        return {"result": True, "message": ""}
