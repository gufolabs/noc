# ---------------------------------------------------------------------
# Cambium.ePMP.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import CambiumePMPProfile


class Script(BaseGetInventory[CambiumePMPProfile]):
    name = "Cambium.ePMP.get_inventory"
