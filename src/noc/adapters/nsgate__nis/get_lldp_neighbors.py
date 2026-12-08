# ---------------------------------------------------------------------
# NSGATE.NIS.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors

from .profile import NSGATENISProfile


class Script(BaseGetLLDPNeighbors[NSGATENISProfile]):
    name = "NSGATE.NIS.get_lldp_neighbors"
