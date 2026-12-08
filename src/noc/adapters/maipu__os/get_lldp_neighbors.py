# ---------------------------------------------------------------------
# Maipu.OS.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors

from .profile import MaipuOSProfile


class Script(BaseGetLLDPNeighbors[MaipuOSProfile]):
    name = "Maipu.OS.get_lldp_neighbors"
