# ---------------------------------------------------------------------
# 3Com.4500.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import _3Com4500Profile


class Script(BaseGetChassisID[_3Com4500Profile]):
    name = "3Com.4500.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+First mac address\s+:\s+(?P<mac>\S+)$", re.MULTILINE)

    SNMP_GETNEXT_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress"]]}

    def execute_cli(self, **kwargs: Any):
        v = self.cli("display device manuinfo", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
