# ---------------------------------------------------------------------
# Alstec.MSPU.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import AlstecMSPUProfile


class Script(BaseGetIfindexes[AlstecMSPUProfile]):
    name = "Alstec.MSPU.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
