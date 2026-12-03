# ---------------------------------------------------------------------
# Cisco.SANOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import CiscoSANOSProfile


class Script(BaseGetFQDN[CiscoSANOSProfile]):
    name = "Cisco.SANOS.get_fqdn"
    always_prefer = "S"

    rx_hostname = re.compile(r"^switchname\s+(?P<hostname>\S+)", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain[ \-]name\s+(?P<domain>\S+)", re.MULTILINE)

    def execute_cli(self) -> str:
        v = self.cli("show running-config | i switchname")
        fqdn = []
        match = self.rx_hostname.search(v)
        if match:
            fqdn.append(match.group("hostname"))
        v = self.cli("show running-config | i domain-name")
        match = self.rx_domain_name.search(v)
        if match:
            fqdn.append(match.group("domain"))
        return ".".join(fqdn)
