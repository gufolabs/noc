# ---------------------------------------------------------------------
# Qtech.QSW2500.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import QtechQSW2500Profile


class Script(BaseGetInventory[QtechQSW2500Profile]):
    name = "Qtech.QSW2500.get_inventory"
