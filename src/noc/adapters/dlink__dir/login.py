# ---------------------------------------------------------------------
# DLink.DIR.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ilogin import BaseLogin, Login

from .profile import DLinkDIRProfile


class Script(BaseLogin[DLinkDIRProfile]):
    """
    Try to log in
    """

    name = "DLink.DIR.login"
    requires = []

    def execute(self) -> Login:
        try:
            self.http.get("/")
            return {"result": True, "message": ""}
        except Exception as e:
            return {"result": False, "message": str(e)}
