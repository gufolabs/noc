# ---------------------------------------------------------------------
# EdgeCore.ES.get_dhcp_binding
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

from .profile import EdgeCoreESProfile


class Script(BaseGetDHCPBinding[EdgeCoreESProfile]):
    name = "EdgeCore.ES.get_dhcp_binding"
    rx_line = re.compile(
        r"^(?P<mac>\S+)\s+(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<expire>.+?)\s+(?P<type>dhcp-snooping)\s+(?P<vlan>\d+)\s+(?P<interface>.+?)$",
        re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        try:
            data = self.cli("show ip dhcp snooping binding")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        now = dt.datetime.now()
        basetimestamp = int(time.mktime(now.timetuple()))
        r = []
        for l in data.split("\n"):
            match = self.rx_line.match(l.strip().lower())
            if match:
                d = match.group("expire")
                if d == "infinite":
                    expire = d
                else:
                    expire = dt.datetime.fromtimestamp(basetimestamp + int(d))
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "expiration": expire,
                        "type": "A",  # Automatic
                    }
                )
        return cast("list[GetDHCPBindingItem]", r)
