# ---------------------------------------------------------------------
# IBM.NOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import IBMNOSProfile


class Script(BaseGetFQDN[IBMNOSProfile]):
    name = "IBM.NOS.get_fqdn"

    rx_hostname = re.compile(r"^hostname\s+\"(?P<hostname>\S+)\"", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip dns domain\-name\s+(?P<domain>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        h = self.cli("show running-config | include hostname")
        d = self.cli("show running-config | include domain-name")
        fqdn = []
        match = self.rx_hostname.search(h)
        if match:
            fqdn.append(match.group("hostname"))
        match = self.rx_domain_name.search(d)
        if match:
            fqdn.append(match.group("domain"))
        return ".".join(fqdn)
