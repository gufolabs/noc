# ---------------------------------------------------------------------
# HP.1910.get_interface_index
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_interface_index import BaseGetIfIndex

from .profile import HP1910Profile


class Script(BaseGetIfIndex[HP1910Profile]):
    name = "HP.1910.get_interface_index"
    rx_line = re.compile(r"Interface = \S+, Ifindex = (?P<index>\d+)")

    def execute(self, interface, **kwargs: Any):
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                interface = interface.replace("Gi ", "GigabitEthernet")
                interface = interface.replace("Vl ", "Vlan-interface")
                for iface in self.snmp.get_tables(["1.3.6.1.2.1.31.1.1.1.1"], bulk=True):
                    if iface[1] == interface:
                        iface_index = iface[0]
                        break
                return iface_index

        """
        try:
             c = self.cli("show snmp mib ifmib ifindex %s" % interface)
         except self.CLISyntaxError:
             return None
         match = self.ensure_search(self.rx_line, c)
         if match:
             iface_index = int(match.group("index"))
        return iface_index
        """
        return None
