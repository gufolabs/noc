# ---------------------------------------------------------------------
# ElectronR.KO01M.login
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.login import BaseLogin, Login

from .profile import ElectronRKO01MProfile


class Script(BaseLogin[ElectronRKO01MProfile]):
    """
    Try to log in
    """

    name = "ElectronR.KO01M.login"
    requires = []

    def execute(self, **kwargs: Any) -> Login:
        return {"result": True, "message": ""}
