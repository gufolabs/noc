# ---------------------------------------------------------------------
# Huawei.VRP3.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import HuaweiVRP3Profile


class Script(BaseGetIfindexes[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
