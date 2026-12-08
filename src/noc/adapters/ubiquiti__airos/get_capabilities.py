# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import UbiquitiAirOSProfile


class Script(BaseGetCapabilities[UbiquitiAirOSProfile]):
    name = "Ubiquiti.AirOS.get_capabilities"
