# ---------------------------------------------------------------------
# ElectronR.KO01M.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ElectronRKO01MProfile


class Script(BaseGetChassisID[ElectronRKO01MProfile]):
    name = "ElectronR.KO01M.get_chassis_id"
    cache = True

    SNMP_GET_OIDS = {"SNMP": ["1.3.6.1.4.1.35419.1.1.6.0"]}
