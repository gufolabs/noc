# ---------------------------------------------------------------------
# Ttronics.KUB.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import TtronicsKUBProfile


class Script(BaseGetChassisID[TtronicsKUBProfile]):
    name = "Ttronics.KUB.get_chassis_id"
    cache = True

    SNMP_GET_OIDS = {"SNMP": ["1.3.6.1.4.1.51315.1.20.0"]}
