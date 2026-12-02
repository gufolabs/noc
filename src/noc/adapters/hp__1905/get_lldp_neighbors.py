# ---------------------------------------------------------------------
# HP.1905.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetlldpneighbors import BaseGetLLDPNeighbors

from .profile import HP1905Profile


class Script(BaseGetLLDPNeighbors[HP1905Profile]):
    name = "HP.1905.get_lldp_neighbors"
