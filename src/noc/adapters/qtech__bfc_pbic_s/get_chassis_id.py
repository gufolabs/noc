# ---------------------------------------------------------------------
# Qtech.BFC_PBIC_S.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import QtechBFCPBICSProfile


class Script(BaseGetChassisID[QtechBFCPBICSProfile]):
    name = "Qtech.BFC_PBIC_S.get_chassis_id"
    cache = True

    SNMP_GET_OIDS = {"SNMP": ["1.3.6.1.3.55.1.2.2.0"]}
