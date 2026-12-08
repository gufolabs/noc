# ---------------------------------------------------------------------
# Nateks.FlexGainACE24.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import NateksFlexGainACE24Profile


class Script(BaseGetInventory[NateksFlexGainACE24Profile]):
    name = "Nateks.FlexGainACE24.get_inventory"
