# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_dhcp_binding
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_dhcp_binding import BaseGetDHCPBinding, GetDHCPBindingItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetDHCPBinding[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_dhcp_binding"

    def execute(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        r = []
        now = dt.datetime.now()
        for n, f, v in self.cli_detail("/ip dhcp-server lease print detail without-paging"):
            r.append(
                {
                    "ip": v["address"],
                    "mac": v["mac-address"],
                    "type": "A",
                    "expiration": now,  # @todo: Calculate expiration
                }
            )
        return cast("list[GetDHCPBindingItem]", r)
