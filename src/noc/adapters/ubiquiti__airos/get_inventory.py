# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import UbiquitiAirOSProfile


class Script(BaseGetInventory[UbiquitiAirOSProfile]):
    name = "Ubiquiti.AirOS.get_inventory"
