# ---------------------------------------------------------------------
# Supertel.K2X.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress

# NOC modules
from noc.core.script.base import BaseScript
from noc.sa.interfaces.igetvlans import IGetVlans


class Script(BaseScript):
    name = "Supertel.K2X.get_vlans"
    interface = IGetVlans

    rx_vlan = re.compile(
        r"^\s*(?P<vlan>\d+)\s+(?P<name>.+?)\s+(\S+|)\s+\S+\s+(\S+ \S+|\S+)\s*$", re.MULTILINE
    )

    def execute(self):
        r = []
        # Try snmp first
        if self.has_snmp():
            with suppress(self.snmp.TimeOutError):
                r.extend(
                    {"vlan_id": vlan, "name": name}
                    for vlan, name in self.snmp.join_tables(
                        "1.3.6.1.2.1.17.7.1.4.2.1.3", "1.3.6.1.2.1.17.7.1.4.3.1.1"
                    )
                )
                return r

        # Fallback to CLI
        r.extend(
            {"vlan_id": int(match.group("vlan")), "name": match.group("name")}
            for match in self.rx_vlan.finditer(self.cli("show vlan"))
        )
        return r
