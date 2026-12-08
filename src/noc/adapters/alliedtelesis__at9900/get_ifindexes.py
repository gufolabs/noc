# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetIfindexes[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
