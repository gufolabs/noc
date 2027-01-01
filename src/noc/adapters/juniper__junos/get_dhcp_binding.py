# ---------------------------------------------------------------------
# Juniper.JUNOS.get_dhcp_binding
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import re
import time
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_dhcp_binding import BaseGetDHCPBinding, GetDHCPBindingItem

from .profile import JuniperJUNOSProfile


class Script(BaseGetDHCPBinding[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_dhcp_binding"

    rx_line = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+\d+\s+(?P<mac>\S+)\s+"
        r"(?P<expires>\d+)\s+BOUND\s+\S+\s*$",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        if not self.profile.command_exist(self, "dhcp server"):
            return []
        r = []
        data = self.cli("show dhcp server binding")
        for match in self.rx_line.finditer(data):
            e = match.group("expires")
            expire = dt.datetime.fromtimestamp(time.time() + int(e))
            r.append(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "expiration": expire,
                    "type": "A",
                }
            )
        return cast("list[GetDHCPBindingItem]", r)
