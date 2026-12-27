# ---------------------------------------------------------------------
# Huawei.VRP.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import HuaweiVRPProfile


class Script(BaseGetFQDN[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_fqdn"

    always_prefer = "S"

    rx_hostname = re.compile(r"^\s*sysname\s+(?P<hostname>\S+)", re.MULTILINE)
    rx_hostname_lldp = re.compile(r"^\s*System name\s+:\s*(?P<hostname>\S+)", re.MULTILINE)
    rx_domain_name = re.compile(r"^ip domain[ \-]name\s+(?P<domain>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        if self.has_capability("Network | LLDP"):
            with suppress(self.CLISyntaxError):
                v2 = self.cli("display lldp local | include System name")
                match = self.rx_hostname_lldp.search(v2)
                if match:
                    return match.group("hostname")

        v = self.cli("display current-configuration | include sysname")
        fqdn = []
        match = self.rx_hostname.search(v)
        if match:
            fqdn.append(match.group("hostname"))
        match = self.rx_domain_name.search(v)
        if match:
            fqdn.append(match.group("domain"))
        return ".".join(fqdn)
