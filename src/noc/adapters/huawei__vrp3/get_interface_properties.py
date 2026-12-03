# ----------------------------------------------------------------------
# Huawei.VRP3.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetinterfaceproperties import BaseGetInterfaceProperties

from .profile import HuaweiVRP3Profile


class Script(BaseGetInterfaceProperties[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_interface_properties"

    SNMP_NAME_TABLE = "IF-MIB::ifName"
