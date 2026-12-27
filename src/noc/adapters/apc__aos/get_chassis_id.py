# ---------------------------------------------------------------------
# APC.AOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC
from noc.core.mib import mib
from noc.core.text import parse_kv

from .profile import APCAOSProfile


class Script(BaseGetChassisID[APCAOSProfile]):
    name = "APC.AOS.get_chassis_id"

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 2]]}

    def execute_cli(self, **kwargs: Any):
        v = self.cli("about", cached=True)

        s = parse_kv({"mac address": "mac"}, v)
        if s:
            s = s["mac"].replace(" ", ":")
            return [{"first_chassis_mac": MAC(s), "last_chassis_mac": MAC(s)}]
        raise self.NotSupportedError
