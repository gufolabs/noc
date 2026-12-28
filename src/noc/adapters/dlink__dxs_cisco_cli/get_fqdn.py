# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetFQDN[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_fqdn"

    rx_hostname = re.compile(r"^hostname (?P<hostname>\S+)$", re.MULTILINE)
    #    rx_domain_name = re.compile(r"^ip domain-name (?P<domain>\S+)$",
    #                                re.MULTILINE)

    def execute(self, **kwargs: Any) -> str:
        v = self.cli("show running-config | include hostname")
        match = self.rx_hostname.search(v)
        if match:
            return match.group("hostname")
            #            match = self.rx_domain_name.search(v)
            #            if match:
            #                fqdn = "%s.%s" % (fqdn, match.group("domain"))
        return "None"
