# ---------------------------------------------------------------------
# NSN.TIMOS.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import NSNTIMOSProfile


class Script(BaseGetIfindexes[NSNTIMOSProfile]):
    name = "NSN.TIMOS.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
