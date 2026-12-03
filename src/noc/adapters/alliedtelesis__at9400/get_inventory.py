# ---------------------------------------------------------------------
# AlliedTelesis.AT9400.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import AlliedTelesisAT9400Profile


class Script(BaseGetInventory[AlliedTelesisAT9400Profile]):
    name = "AlliedTelesis.AT9400.get_inventory"
