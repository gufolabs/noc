# ---------------------------------------------------------------------
# Juniper.JUNOSe.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import JuniperJUNOSeProfile


class Script(BaseGetInterfaceStatusEx[JuniperJUNOSeProfile]):
    name = "Juniper.JUNOSe.get_interface_status_ex"

    IFNAME_OID = "IF-MIB::ifDescr"
