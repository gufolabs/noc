# ---------------------------------------------------------------------
# HP.1905.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.adapters.types import MAC, IPv4

from .profile import HP1905Profile


class Script(BaseGetARP[HP1905Profile]):
    name = "HP.1905.get_arp"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                for v in self.snmp.get_tables(
                    ["1.3.6.1.2.1.4.22.1.1", "1.3.6.1.2.1.4.22.1.2", "1.3.6.1.2.1.4.22.1.3"],
                    bulk=True,
                ):
                    iface = self.snmp.get("1.3.6.1.2.1.31.1.1.1.1." + v[1], cached=True)  # IF-MIB
                    if not iface:
                        oid = "1.3.6.1.2.1.2.2.1.2." + v[1]
                        iface = self.snmp.get(oid, cached=True)
                    mac = ":".join(f"{ord(c):02x}" for c in v[2])
                    ip = [f"{ord(c):02x}" for c in v[3]]
                    ip = ".".join(str(int(c, 16)) for c in ip)
                    r.append({"ip": IPv4(ip), "mac": MAC(mac), "interface": iface})
                return cast("list[GetARPItem]", r)

        # Fallback to CLI
        msg = "Not implemented"
        raise Exception(msg)
