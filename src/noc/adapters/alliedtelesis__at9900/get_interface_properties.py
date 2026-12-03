# ----------------------------------------------------------------------
# AlliedTelesis.AT9900.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetinterfaceproperties import BaseGetInterfaceProperties

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetInterfaceProperties[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_interface_properties"

    SNMP_NAME_TABLE = "IF-MIB::ifName"
