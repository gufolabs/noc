# ---------------------------------------------------------------------
# Maipu.OS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable

from .profile import MaipuOSProfile


class Script(BaseGetMACAddressTable[MaipuOSProfile]):
    name = "Maipu.OS.get_mac_address_table"
