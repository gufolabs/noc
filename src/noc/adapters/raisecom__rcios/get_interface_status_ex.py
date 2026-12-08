# ---------------------------------------------------------------------
# Raisecom.RCIOS.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import RaisecomRCIOSProfile


class Script(BaseGetInterfaceStatusEx[RaisecomRCIOSProfile]):
    name = "Raisecom.RCIOS.get_interface_status_ex"

    MAX_REPETITIONS = 10
    MAX_GETNEXT_RETIRES = 0

    IFNAME_OID = "IF-MIB::ifDescr"
