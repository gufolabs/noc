# ---------------------------------------------------------------------
# Eltex.SMG.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_chassis_id import Script as GetChassisIDScript


class Script(GetChassisIDScript):
    name = "Eltex.SMG.get_chassis_id"
    cache = True
    SNMP_GET_OIDS = {"SNMP": ["1.3.6.1.2.1.2.2.1.6.1"]}
