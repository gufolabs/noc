# ---------------------------------------------------------------------
# Huawei.MA5300.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import HuaweiMA5300Profile


class Script(BaseGetIfindexes[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifDescr"
