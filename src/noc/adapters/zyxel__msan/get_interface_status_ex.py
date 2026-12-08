# ---------------------------------------------------------------------
# Zyxel.MSAN.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import ZyxelMSANProfile


class Script(BaseGetInterfaceStatusEx[ZyxelMSANProfile]):
    name = "Zyxel.MSAN.get_interface_status_ex"

    IFNAME_OID = "IF-MIB::ifDescr"
