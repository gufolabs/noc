# ---------------------------------------------------------------------
# Vitesse.VSC.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import VitesseVSCProfile


class Script(BaseGetInventory[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_inventory"
