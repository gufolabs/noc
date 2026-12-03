# ---------------------------------------------------------------------
# Rubytech.l2ms.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import Rubytechl2msProfile


class Script(BaseGetInventory[Rubytechl2msProfile]):
    name = "Rubytech.l2ms.get_inventory"
