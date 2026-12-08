# ---------------------------------------------------------------------
# Alentis.NetPing.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import AlentisNetPingProfile


class Script(BaseGetChassisID[AlentisNetPingProfile]):
    name = "Alentis.NetPing.get_chassis_id"
    cache = True

    always_prefer = "S"

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 1]]}

    def execute_cli(self, **kwargs):
        # Fallback to HTTP
        data = self.profile.var_data(self, "/setup_get.cgi")
        mac = data["mac"]
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
