# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetInventory[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_inventory"
