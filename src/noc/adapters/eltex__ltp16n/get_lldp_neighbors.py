# ---------------------------------------------------------------------
# Eltex.LTP16N.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors

from .profile import EltexLTP16NProfile


class Script(BaseGetLLDPNeighbors[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_lldp_neighbors"
    always_prefer = "S"
