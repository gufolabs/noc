# ---------------------------------------------------------------------
# Huawei.VRP.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import HuaweiVRPProfile


class Script(BaseGetInterfaceStatusEx[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_interface_status_ex"

    def get_iftable(self, oid, ifindexes=None):
        if self.is_cx200X:
            ifindexes = None
        return super().get_iftable(oid, ifindexes)
