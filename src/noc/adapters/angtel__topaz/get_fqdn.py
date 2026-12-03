# ---------------------------------------------------------------------
# Angtel.Topaz.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import AngtelTopazProfile


class Script(BaseGetFQDN[AngtelTopazProfile]):
    name = "Angtel.Topaz.get_fqdn"

    always_prefer = "S"

    rx_hostname = re.compile(r"System\sName\s*:\s*(?P<hostname>.+)")

    def execute_cli(self, **kwargs) -> str:
        v = self.cli("show system", cached=True)
        match = self.rx_hostname.search(v)
        if match:
            return match.group("hostname")
        return ""
