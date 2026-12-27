# ---------------------------------------------------------------------
# Eltex.WOPLR.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EltexWOPLRProfile


class Script(BaseGetChassisID[EltexWOPLRProfile]):
    name = "Eltex.WOPLR.get_chassis_id"

    rx_mac_wan = re.compile(r"^\s*factory-wan-mac\s*(\||:)\s*(?P<wan_mac>\S+)", re.MULTILINE)
    rx_mac_lan = re.compile(r"^\s*factory-lan-mac\s*(\||:)\s*(?P<lan_mac>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs):
        d = self.cli("monitoring information", cached=True)
        match = self.ensure_search(self.rx_mac_wan, d)
        wan_mac = match.group("wan_mac")

        match = self.ensure_search(self.rx_mac_lan, d)
        lan_mac = match.group("lan_mac")
        return [{"first_chassis_mac": wan_mac, "last_chassis_mac": lan_mac}]
