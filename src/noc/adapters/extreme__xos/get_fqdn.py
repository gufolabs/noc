# ---------------------------------------------------------------------
# Extreme.XOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import ExtremeXOSProfile


class Script(BaseGetFQDN[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_fqdn"
    rx_hostname = re.compile(r"^SysName:\s+(?P<hostname>\S+)", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain[ \-]name\s+(?P<domain>\S+)", re.MULTILINE)

    always_prefer = "S"

    def execute_cli(self) -> str:
        v = self.cli("show switch | include SysName")
        fqdn = []
        match = self.rx_hostname.search(v)
        if match:
            fqdn.append(match.group("hostname"))
        match = self.rx_domain_name.search(v)
        if match:
            fqdn.append(match.group("domain"))
        return ".".join(fqdn)
