# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import MikroTikRouterOSProfile


class Script(BaseGetFQDN[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_fqdn"
    always_prefer = "S"

    def execute_cli(self, **kwargs: Any) -> str:
        s = self.cli("/system identity print")
        if s and "name: " in s:
            return s.split(":", 1)[1].strip()
        return "MikroTik"
