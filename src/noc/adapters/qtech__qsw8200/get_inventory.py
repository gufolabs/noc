# ---------------------------------------------------------------------
# Qtech.QSW8200.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import QtechQSW8200Profile


class Script(BaseGetInventory[QtechQSW8200Profile]):
    name = "Qtech.QSW8200.get_inventory"
