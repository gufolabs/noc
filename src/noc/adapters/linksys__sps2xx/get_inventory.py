# ---------------------------------------------------------------------
# Linksys.SPS2xx.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import LinksysSPS2xxProfile


class Script(BaseGetInventory[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_inventory"
