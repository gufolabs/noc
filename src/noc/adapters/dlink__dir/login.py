# ---------------------------------------------------------------------
# DLink.DIR.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.login import BaseLogin, Login

from .profile import DLinkDIRProfile


class Script(BaseLogin[DLinkDIRProfile]):
    """
    Try to log in
    """

    name = "DLink.DIR.login"
    requires = []

    def execute(self, **kwargs: Any) -> Login:
        try:
            self.http.get("/")
            return {"result": True, "message": ""}
        except Exception as e:
            return {"result": False, "message": str(e)}
