# ---------------------------------------------------------------------
# Eltex.MES5448.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import EltexMES5448Profile


class Script(BaseGetFQDN[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_fqdn"

    rx_hostname = re.compile(r"^hostname (?P<hostname>\S+)$", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain name (?P<domain>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        fqdn = ""
        v = self.cli("show startup-config", cached=True)
        match = self.rx_hostname.search(v)
        if match:
            fqdn = match.group("hostname").strip('"')
            match = self.rx_domain_name.search(v)
            if match:
                fqdn = fqdn + "." + match.group("domain")
        return fqdn
