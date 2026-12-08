# ---------------------------------------------------------------------
# HP.OfficeConnect.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors

from .profile import HPOfficeConnectProfile


class Script(BaseGetLLDPNeighbors[HPOfficeConnectProfile]):
    name = "HP.OfficeConnect.get_lldp_neighbors"
