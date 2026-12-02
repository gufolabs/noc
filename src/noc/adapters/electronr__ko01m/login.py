# ---------------------------------------------------------------------
# ElectronR.KO01M.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ilogin import BaseLogin, Login

from .profile import ElectronRKO01MProfile


class Script(BaseLogin[ElectronRKO01MProfile]):
    """
    Try to log in
    """

    name = "ElectronR.KO01M.login"
    requires = []

    def execute(self) -> Login:
        return {"result": True, "message": ""}
