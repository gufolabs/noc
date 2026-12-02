# ---------------------------------------------------------------------
# Linksys.SWR.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ilogin import BaseLogin, Login
from noc.core.error import NOCError

from .profile import LinksysSRWProfile


class Script(BaseLogin[LinksysSRWProfile]):
    """
    Try to log in
    """

    name = "Linksys.SRW.login"
    requires = []

    def execute(self) -> Login:
        try:
            self.cli("\x1a")
            return {"result": True, "message": ""}
        except NOCError as e:
            return {"result": False, "message": f"Error: {e.default_msg} ({e!r})"}
        except Exception as e:
            return {"result": False, "message": f"Exception: {e!r}"}
