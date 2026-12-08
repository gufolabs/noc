# ---------------------------------------------------------------------
# AlliedTelesis.AT8100.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import AlliedTelesisAT8100Profile


class Script(BaseGetInventory[AlliedTelesisAT8100Profile]):
    name = "AlliedTelesis.AT8100.get_inventory"
