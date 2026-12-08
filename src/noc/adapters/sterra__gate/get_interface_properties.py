# ---------------------------------------------------------------------
# STerra.Gate.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import STerraGateProfile


class Script(BaseGetInterfaceProperties[STerraGateProfile]):
    name = "STerra.Gate.get_interface_properties"

    SNMP_NAME_TABLE = "IF-MIB::ifName"
