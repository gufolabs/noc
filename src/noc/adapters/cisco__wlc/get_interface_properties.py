# ----------------------------------------------------------------------
# Cisco.WLC.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import CiscoWLCProfile


class Script(BaseGetInterfaceProperties[CiscoWLCProfile]):
    name = "Cisco.WLC.get_interface_properties"

    SNMP_NAME_TABLE = "IF-MIB::ifName"
