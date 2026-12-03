# ---------------------------------------------------------------------
# AlliedTelesis.AT8000.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import AlliedTelesisAT8000Profile


class Script(BaseGetInventory[AlliedTelesisAT8000Profile]):
    name = "AlliedTelesis.AT8000.get_inventory"
