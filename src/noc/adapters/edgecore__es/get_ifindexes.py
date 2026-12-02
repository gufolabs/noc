# ---------------------------------------------------------------------
# EdgeCore.ES..get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import EdgeCoreESProfile


class Script(BaseGetIfindexes[EdgeCoreESProfile]):
    name = "EdgeCore.ES.get_ifindexes"
    INTERFACE_NAME_OID = "IF-MIB::ifName"
