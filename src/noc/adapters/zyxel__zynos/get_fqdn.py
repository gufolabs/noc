# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import ZyxelZyNOSProfile


class Script(BaseGetFQDN[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_fqdn"

    rx_hostname = re.compile(r"^System Name\s+:\s+(?P<hostname>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> str:
        fqdn = ""
        v = self.cli("show system-information")
        match = self.rx_hostname.search(v)
        if match:
            fqdn = match.group("hostname")
        return fqdn
