# ----------------------------------------------------------------------
# Juniper.JUNOS.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import JuniperJUNOSProfile


class Script(BaseGetInterfaceProperties[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_interface_properties"

    def interface_filter(self, interface):
        return self.profile.valid_interface_name(self, interface)
