# ---------------------------------------------------------------------
# HP.Aruba.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib
from noc.core.text import parse_kv

from .profile import HPArubaProfile


class Script(BaseGetChassisID[HPArubaProfile]):
    name = "HP.Aruba.get_chassis_id"

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 3718]]}
    parse_map = {
        "base mac address": "mac",
    }

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show system", cached=True)
        v = parse_kv(self.parse_map, v)
        return {"first_chassis_mac": v["mac"], "last_chassis_mac": v["mac"]}
