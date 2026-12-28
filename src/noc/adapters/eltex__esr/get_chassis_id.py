# ---------------------------------------------------------------------
# Eltex.ESR.get_chassis_id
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

from .profile import EltexESRProfile


class Script(BaseGetChassisID[EltexESRProfile]):
    name = "Eltex.ESR.get_chassis_id"
    cache = True

    SNMP_GETNEXT_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress"]]}

    rx_mac = re.compile(r"^\s*System MAC address:\s+(?P<mac>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        c = self.scripts.get_system()
        match = self.ensure_search(self.rx_mac, c)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
