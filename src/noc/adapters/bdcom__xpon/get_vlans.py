# ---------------------------------------------------------------------
# BDCOM.xPON.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2019 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.script.base import BaseScript
from noc.core.text import parse_table
from noc.sa.interfaces.igetvlans import IGetVlans


class Script(BaseScript):
    name = "BDCOM.xPON.get_vlans"
    interface = IGetVlans
    cache = True

    def execute_cli(self):
        r = []
        c = self.cli("show vlan", cached=True)
        r.extend(
            {"vlan_id": i[0], "name": i[2]}
            for i in parse_table(c, allow_wrap=True, n_row_delim=",")
        )
        return r
