# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import AlliedTelesisAT8000SProfile


class Script(BaseGetInventory[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.get_inventory"
