# ----------------------------------------------------------------------
# Planet.WGSD.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import PlanetWGSDProfile


class Script(BaseGetInterfaceProperties[PlanetWGSDProfile]):
    name = "Planet.WGSD.get_interface_properties"

    MAX_GETNEXT_RETIRES = 0
    SNMP_NAME_TABLE = "IF-MIB::ifName"
