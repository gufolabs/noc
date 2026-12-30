# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetARP[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_arp"
    always_prefer = "S"

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        arp = []
        for n, f, r in self.cli_detail("/ip arp print detail without-paging"):
            if "mac-address" in r:
                arp.append(
                    {"ip": r["address"], "mac": r["mac-address"], "interface": r["interface"]}
                )
            else:
                arp.append({"ip": r["address"], "interface": r["interface"]})
        return cast("list[GetARPItem]", arp)
