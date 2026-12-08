# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import UbiquitiAirOSProfile


class Script(BaseGetChassisID[UbiquitiAirOSProfile]):
    name = "Ubiquiti.AirOS.get_chassis_id"
    cache = True

    SNMP_GETNEXT_OIDS = {"SNMP": ["1.2.840.10036.2.1.1.1"]}
