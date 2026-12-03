# ---------------------------------------------------------------------
# Qtech.QOS.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import QtechQOSProfile


class Script(BaseGetInventory[QtechQOSProfile]):
    name = "Qtech.QOS.get_inventory"
