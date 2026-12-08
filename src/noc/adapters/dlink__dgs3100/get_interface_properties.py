# ----------------------------------------------------------------------
# Generic.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import DLinkDGS3100Profile


class Script(BaseGetInterfaceProperties[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_interface_properties"

    SNMP_NAME_TABLE = "IF-MIB::ifName"
