# ---------------------------------------------------------------------
# Cambium.ePMP.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import CambiumePMPProfile


class Script(BaseGetChassisID[CambiumePMPProfile]):
    name = "Cambium.ePMP.get_chassis_id"
    cache = True

    SNMP_GET_OIDS = {
        "SNMP": [
            mib["CAMBIUM-PMP80211-MIB::cambiumLANMACAddress", 0],
            mib["CAMBIUM-PMP80211-MIB::cambiumWirelessMACAddress", 0],
        ]
    }

    def execute_cli(self, **kwargs):
        # Replace # with @ to prevent prompt matching
        r = {}
        v = self.cli("show dashboard", cached=True).strip()
        for e in v.splitlines():
            e = e.strip().split(" ", 1)
            if len(e) == 2:
                r[e[0]] = e[1].strip()
            else:
                r[e[0]] = None
        if r["cambiumConnectedAPMACAddress"]:
            return {
                "first_chassis_mac": r["cambiumConnectedAPMACAddress"],
                "last_chassis_mac": r["cambiumConnectedAPMACAddress"],
            }
