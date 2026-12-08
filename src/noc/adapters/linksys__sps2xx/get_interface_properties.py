# ----------------------------------------------------------------------
# Linksys.SPS2xx.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import LinksysSPS2xxProfile


class Script(BaseGetInterfaceProperties[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_interface_properties"

    SNMP_NAME_TABLE = "IF-MIB::ifName"
