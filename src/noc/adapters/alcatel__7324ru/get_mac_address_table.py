# ---------------------------------------------------------------------
# Alcatel.7324RU.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable

from .profile import Alcatel7324RUProfile


class Script(BaseGetMACAddressTable[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_mac_address_table"
