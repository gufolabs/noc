# ---------------------------------------------------------------------
# Meinberg.LANTIME.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import MeinbergLANTIMEProfile


class Script(BaseGetChassisID[MeinbergLANTIMEProfile]):
    name = "Meinberg.LANTIME.get_chassis_id"

    SNMP_GET_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress", 2]]}
