# ---------------------------------------------------------------------
# Nateks.FlexGainACE16.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinventory import BaseGetInventory

from .profile import NateksFlexGainACE16Profile


class Script(BaseGetInventory[NateksFlexGainACE16Profile]):
    name = "Nateks.FlexGainACE16.get_inventory"
