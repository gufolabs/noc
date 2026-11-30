# ---------------------------------------------------------------------
# PAM Authentication backend
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
import pam

# NOC modules
from noc.config import config

from .base import BaseAuthBackend


class PAMBackend(BaseAuthBackend):
    def authenticate(self, user: str | None = None, password: str | None = None, **kwargs) -> str:
        p = pam.pam()
        r = p.authenticate(user, password, service=config.login.pam_service)
        if not r:
            msg = "PAM authentication failed"
            raise self.LoginError(msg)
        return user
