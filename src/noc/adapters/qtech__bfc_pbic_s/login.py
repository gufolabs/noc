# ---------------------------------------------------------------------
# Qtech.BFC_PBIC_S.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.login import BaseLogin, Login

from .profile import QtechBFCPBICSProfile


class Script(BaseLogin[QtechBFCPBICSProfile]):
    """
    Try to log in
    """

    name = "Qtech.BFC_PBIC_S.login"
    requires = []

    def execute(self, **kwargs: Any) -> Login:
        return {"result": True, "message": ""}
