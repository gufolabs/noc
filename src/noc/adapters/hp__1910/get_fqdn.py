# ---------------------------------------------------------------------
# HP.1910.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import HP1910Profile


class Script(BaseGetFQDN[HP1910Profile]):
    name = "HP.1910.get_fqdn"

    rx_hostname = re.compile(r"^\s*sysname (?P<hostname>\S+)$", re.MULTILINE)
    rx_domain_name = re.compile(r"^domain (?P<domain>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> str:
        fqdn = ""
        v = self.cli("display current-configuration")
        match = self.rx_hostname.search(v)
        if match:
            fqdn = match.group("hostname")
            match = self.rx_domain_name.search(v)
            if match:
                fqdn = fqdn + "." + match.group("domain")
        return fqdn
