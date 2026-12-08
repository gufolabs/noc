# ---------------------------------------------------------------------
# Eltex.SMG.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_interfaces import Script as GetInterfacesScript


class Script(GetInterfacesScript):
    name = "Eltex.SMG.get_interfaces"
    cache = True
