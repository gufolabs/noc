# ---------------------------------------------------------------------
# Planet.WGSD.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import PlanetWGSDProfile


class Script(BaseGetFQDN[PlanetWGSDProfile]):
    name = "Planet.WGSD.get_fqdn"

    rx_hostname = re.compile(r"^hostname (?P<hostname>\S+)$", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain name (?P<domain>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs) -> str:
        # Fallback to CLI
        v = self.cli("show startup-config")
        match = self.rx_hostname.search(v)
        if match:
            fqdn = match.group("hostname")
            match = self.rx_domain_name.search(v)
            if match:
                fqdn = fqdn + "." + match.group("domain")
            return fqdn
