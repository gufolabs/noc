# ---------------------------------------------------------------------
# ZTE.ZXA10.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import ZTEZXA10Profile


class Script(BaseGetIfindexes[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
