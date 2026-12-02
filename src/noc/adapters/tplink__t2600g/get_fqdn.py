# ---------------------------------------------------------------------
# TPLink.T2600G.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import TPLinkT2600GProfile


class Script(BaseGetFQDN[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_fqdn"

    rx_hostname = re.compile(r"^hostname\s+\"(?P<hostname>\S+)\"", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain[ \-]name\s+(?P<domain>\S+)", re.MULTILINE)

    def execute_cli(self) -> str:
        v = self.cli("show running-config | include hostname")
        fqdn = []
        match = self.rx_hostname.search(v)
        if match:
            fqdn.append(match.group("hostname"))
        return ".".join(fqdn)
