# ---------------------------------------------------------------------
# H3C.VRP.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import H3CVRPProfile


class Script(BaseGetInventory[H3CVRPProfile]):
    name = "H3C.VRP.get_inventory"
