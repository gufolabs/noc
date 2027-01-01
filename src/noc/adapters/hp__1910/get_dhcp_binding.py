# ---------------------------------------------------------------------
# HP.1910.get_dhcp_binding
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_dhcp_binding import BaseGetDHCPBinding, GetDHCPBindingItem

from .profile import HP1910Profile


class Script(BaseGetDHCPBinding[HP1910Profile]):
    name = "HP.1910.get_dhcp_binding"

    # TODO !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    rx_line = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+(?P<expire>.+?)\s+(?P<type>Automatic|Manual)$",
        re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        data = self.cli("display dhcp client")
        r = []
        for l in data.split("\n"):
            match = self.rx_line.match(l.strip().lower())
            if match:
                d = match.group("expire")
                if d == "infinite":
                    expire = d
                else:
                    expire = dt.datetime.strptime(d, "%b %d %Y %I:%M %p")
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "expiration": expire,
                        "type": match.group("type")[0].upper(),
                    }
                )
        return cast("list[GetDHCPBindingItem]", r)
