# ---------------------------------------------------------------------
# NSGATE.NIS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable

from .profile import NSGATENISProfile


class Script(BaseGetMACAddressTable[NSGATENISProfile]):
    name = "NSGATE.NIS.get_mac_address_table"

    MAX_REPETITIONS = 10
