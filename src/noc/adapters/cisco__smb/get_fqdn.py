# ----------------------------------------------------------------------
# Cisco.SMB.get_fqdn
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import CiscoSMBProfile


class Script(BaseGetFQDN[CiscoSMBProfile]):
    name = "Cisco.SMB.get_fqdn"
    rx_hostname = re.compile(r"System Name:\s+(?P<hostname>\S+)")

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.cli("show system")
        match = self.ensure_search(self.rx_hostname, v)
        return [match.group("hostname")]
