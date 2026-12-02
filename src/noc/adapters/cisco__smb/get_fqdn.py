# ----------------------------------------------------------------------
# Cisco.SMB.get_fqdn
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import CiscoSMBProfile


class Script(BaseGetFQDN[CiscoSMBProfile]):
    name = "Cisco.SMB.get_fqdn"
    rx_hostname = re.compile(r"System Name:\s+(?P<hostname>\S+)")

    def execute_cli(self) -> str:
        v = self.cli("show system")
        match = self.rx_hostname.search(v)
        return [match.group("hostname")]
