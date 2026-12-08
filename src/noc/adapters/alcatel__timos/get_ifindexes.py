# ---------------------------------------------------------------------
# Alcatel.TIMOS.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import AlcatelTIMOSProfile


class Script(BaseGetIfindexes[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
