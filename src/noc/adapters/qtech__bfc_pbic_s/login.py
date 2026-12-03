# ---------------------------------------------------------------------
# Qtech.BFC_PBIC_S.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ilogin import BaseLogin, Login

from .profile import QtechBFCPBICSProfile


class Script(BaseLogin[QtechBFCPBICSProfile]):
    """
    Try to log in
    """

    name = "Qtech.BFC_PBIC_S.login"
    requires = []

    def execute(self) -> Login:
        return {"result": True, "message": ""}
