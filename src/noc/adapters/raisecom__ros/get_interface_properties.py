# ----------------------------------------------------------------------
# Raisecom.ROS.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_properties import (
    BaseGetInterfaceProperties,
    GetInterfaceProperties,
)

from .profile import RaisecomROSProfile


class Script(BaseGetInterfaceProperties[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_interface_properties"
    requires = []

    def execute(self, **kwargs) -> list[GetInterfaceProperties]:
        if self.is_ifname_use or self.is_version_only_format:
            # In version_only format ifDescr contain interface alias
            self.SNMP_NAME_TABLE = "IF-MIB::ifName"
        return super().execute(**kwargs)
