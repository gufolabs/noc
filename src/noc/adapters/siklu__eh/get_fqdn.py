# ---------------------------------------------------------------------
# Siklu.EH.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import SikluEHProfile


class Script(BaseGetFQDN[SikluEHProfile]):
    name = "Siklu.EH.get_fqdn"
    rx_hostname = re.compile(r"^system\sname\s+:\s*(?P<hostname>\S+)\n", re.MULTILINE)

    always_prefer = "S"

    def execute_cli(self, **kwargs) -> str:
        v = self.cli("show system")
        fqdn = []
        match = self.rx_hostname.search(v)
        if match:
            fqdn.append(match.group("hostname"))
        return ".".join(fqdn)
