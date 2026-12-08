# ---------------------------------------------------------------------
# HP.OfficeConnect.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable

from .profile import HPOfficeConnectProfile


class Script(BaseGetMACAddressTable[HPOfficeConnectProfile]):
    name = "HP.OfficeConnect.get_mac_address_table"
