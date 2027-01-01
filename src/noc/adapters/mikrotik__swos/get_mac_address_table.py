# ---------------------------------------------------------------------
# MikroTik.SwOS.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import MikroTikSwOSProfile


class Script(BaseGetMACAddressTable[MikroTikSwOSProfile]):
    name = "MikroTik.SwOS.get_mac_address_table"

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        links = self.profile.parseBrokenJson(self.http.get("/link.b", cached=True, eof_mark=b"}"))
        macs = self.profile.parseBrokenJson(self.http.get("/!dhost.b", cached=True, eof_mark=b"}"))
        if links.get("prt"):
            prt = int(links["prt"], 16)
            sfp = int(links.get("sfp", "0x0"), 16)
            sfpo = int(links.get("sfpo", "0x0"), 16)
        elif self.is_platform_6port1sfp:
            prt = 6
            sfp = 1
            sfpo = 5
        if sfpo + sfp != prt:
            msg = f"prt={int(prt)} sfp={int(sfp)} sfpo={int(sfpo)}"
            raise self.UnexpectedResultError(msg)
        ports = []
        for port in range(1, prt + 1):
            if port <= sfpo:
                ports.append(f"Port{int(port)}")
            elif sfp > 1:
                ports.append(f"SFP{int(int(port) - sfpo)}")
            else:
                ports.append("SFP")

        for record in macs:
            iface_num = int(record["prt"], 16)
            if self.is_platform_6port1sfp:
                for i in range(8):
                    if (iface_num >> i) & 1:
                        iface_num = i
                        break
            vlan_id = int(record["vid"], 16)
            if vlan_id == 0:  # MikroTik specific
                vlan_id = 1
            r.append(
                {
                    "vlan_id": vlan_id,
                    "mac": record["adr"],
                    "interfaces": [ports[iface_num]],
                    "type": "D",
                }
            )
        return cast("list[GetMACAddressTableItem]", r)
