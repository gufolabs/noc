# ---------------------------------------------------------------------
# Telindus.SHDSL.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import TelindusSHDSLProfile


class Script(BaseGetChassisID[TelindusSHDSLProfile]):
    name = "Telindus.SHDSL.get_chassis_id"
    cache = True

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 1]]}
