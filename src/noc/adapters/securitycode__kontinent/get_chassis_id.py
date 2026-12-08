# ---------------------------------------------------------------------
# SecurityCode.Kontinent.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import SecurityCodeKontinentProfile


class Script(BaseGetChassisID[SecurityCodeKontinentProfile]):
    name = "SecurityCode.Kontinent.get_chassis_id"

    SNMP_GETNEXT_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress"]]}
