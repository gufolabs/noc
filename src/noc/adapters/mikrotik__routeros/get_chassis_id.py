# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import MikroTikRouterOSProfile


class Script(BaseGetChassisID[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_chassis_id"
    cache = True

    def execute_cli(self, **kwargs: Any):
        macs = []
        macs += [
            d["mac-address"]
            for n, f, d in self.cli_detail(
                "/interface ethernet print detail without-paging", cached=True
            )
        ]
        macs.sort()
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
