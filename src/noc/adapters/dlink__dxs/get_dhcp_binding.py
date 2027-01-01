# ---------------------------------------------------------------------
# DLink.DxS.get_dhcp_binding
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

from .profile import DLinkDxSProfile


class Script(BaseGetDHCPBinding[DLinkDxSProfile]):
    name = "DLink.DxS.get_dhcp_binding"
    rx_line = re.compile(
        r"^(?P<name>\S+)\s+(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+(?P<type>Ethernet)\s+(?P<status>Automatic|Manual)\s+(?P<expire>.+?)",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetDHCPBindingItem]:
        try:
            data = self.cli("show dhcp_binding")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = []
        for match in self.rx_line.finditer(data.lower()):
            d = match.group("expire")
            if d == "infinite":
                expire = d
            else:
                expire = dt.datetime.fromtimestamp(time.time() + int(d))
            r.append(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "expiration": expire,
                    "type": match.group("status")[0].upper(),
                }
            )
        return cast("list[GetDHCPBindingItem]", r)
