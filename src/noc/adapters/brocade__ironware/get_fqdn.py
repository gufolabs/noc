# ---------------------------------------------------------------------
# Brocade.IronWare.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import BrocadeIronWareProfile


class Script(BaseGetFQDN[BrocadeIronWareProfile]):
    """
    Get switch FQDN
    @todo: find more clean way
    """

    name = "Brocade.IronWare.get_fqdn"

    rx_hostname = re.compile(r"^hostname\s+(?P<hostname>\S+)", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain-name\s+(?P<domain>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.cli("show running-config | include ^(hostname|ip domain-name)")
        fqdn = []
        match = self.rx_hostname.search(v)
        if match:
            fqdn.append(match.group("hostname"))
        match = self.rx_domain_name.search(v)
        if match:
            fqdn.append(match.group("domain"))
        return ".".join(fqdn)
