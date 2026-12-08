# ---------------------------------------------------------------------
# TPLink.T2600G.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors

from .profile import TPLinkT2600GProfile


class Script(BaseGetLLDPNeighbors[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_lldp_neighbors"
