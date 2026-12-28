# ---------------------------------------------------------------------
# Cisco.IOS.get_interface_index
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_interface_index import BaseGetIfIndex

from .profile import CiscoIOSProfile


class Script(BaseGetIfIndex[CiscoIOSProfile]):
    name = "Cisco.IOS.get_interface_index"
    rx_line = re.compile(r"Interface = \S+, Ifindex = (?P<index>\d+)")

    def execute(self, interface, **kwargs: Any):
        try:
            c = self.cli(f"show snmp mib ifmib ifindex {interface}")
        except self.CLISyntaxError:
            return None

        match = self.ensure_search(self.rx_line, c)
        if match:
            return int(match.group("index"))
        return None
