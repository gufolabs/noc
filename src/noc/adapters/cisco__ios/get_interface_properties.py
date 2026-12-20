# ----------------------------------------------------------------------
# Cisco.IOS.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import CiscoIOSProfile


class Script(BaseGetInterfaceProperties[CiscoIOSProfile]):
    name = "Cisco.IOS.get_interface_properties"

    def interface_filter(self, interface) -> bool:
        """
        Check interface by name, False is ignored
        Args:
            interface: Interface name
        """
        try:
            self.profile.convert_interface_name(interface)
        except ValueError:
            return False
        return True
