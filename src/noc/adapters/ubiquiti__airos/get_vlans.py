# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2013 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# Python modules
import re

# NOC modules
from noc.core.script.base import BaseScript
from noc.sa.interfaces.igetvlans import IGetVlans


class Script(BaseScript):
    name = "Ubiquiti.AirOS.get_vlans"
    interface = IGetVlans
    rx_vlan = re.compile(r"vlan.\d+.id=(?P<vlan>\d+)", re.MULTILINE)

    def execute(self):
        return [
            {"vlan_id": int(match.group("vlan"))}
            for match in self.rx_vlan.finditer(self.cli("cat /tmp/system.cfg"))
        ]
