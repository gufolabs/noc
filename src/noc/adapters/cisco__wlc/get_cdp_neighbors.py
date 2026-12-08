# ---------------------------------------------------------------------
# Cisco.WLC.get_cdp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_cdp_neighbors import BaseGetCDPNeighbors

from .profile import CiscoWLCProfile


class Script(BaseGetCDPNeighbors[CiscoWLCProfile]):
    name = "Cisco.WLC.get_cdp_neighbors"
