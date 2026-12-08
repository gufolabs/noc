# ---------------------------------------------------------------------
# Planet.WGSD.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import PlanetWGSDProfile


class Script(BaseGetIfindexes[PlanetWGSDProfile]):
    name = "Planet.WGSD.get_ifindexes"
    cache = True
    requires = []

    MAX_GETNEXT_RETIRES = 0
    INTERFACE_NAME_OID = "IF-MIB::ifName"
