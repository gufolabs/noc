# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetFQDN[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_fqdn"

    rx_hostname = re.compile(r"^\s*Name\s*:\s*(?P<hostname>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> str:
        v = self.cli("show snmp-server | include Name")
        match = self.rx_hostname.search(v)
        if match:
            return match.group("hostname")
        return "None"
