# ---------------------------------------------------------------------
# DLink.DxS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC
from noc.core.mib import mib
from noc.core.text import parse_table
from noc.core.validators import is_mac

from .profile import DLinkDxSProfile


class Script(BaseGetChassisID[DLinkDxSProfile]):
    name = "DLink.DxS.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^MAC [Aa]ddress\s+:\s*(?P<id>\S+)", re.MULTILINE)
    rx_line = re.compile(
        r"^\s*\d+\s+(?:\S+\s+)?"
        r"([0-9A-F]{2}-[0-9A-F]{2}-[0-9A-F]{2}-[0-9A-F]{2}-"
        r"[0-9A-F]{2}-[0-9A-F]{2})\s+CPU\s+Self\s*(?:\S*\s*)?$",
        re.MULTILINE,
    )

    SNMP_GETNEXT_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress"]]}

    def execute_cli(self, **kwargs: Any):
        match = self.ensure_search(self.rx_mac, self.scripts.get_switch())
        mac = match.group("id")
        # Found on DES-1210-10/ME/B2 version 10.05.B030
        # Need testing
        if self.is_chassis_mac_10:
            return [{"first_chassis_mac": mac, "last_chassis_mac": MAC(mac).shift(9)}]

        macs = []
        with suppress(self.CLISyntaxError):
            v = self.cli("show fdb static", cached=True)
            macs = self.rx_line.findall(v)
            if macs:
                found = False
                for m in macs:
                    if m == mac:
                        found = True
                        break
                if not found:
                    macs.append(mac)
        if self.is_stack:
            with suppress(self.CLISyntaxError):
                v = self.cli("show stack_information", cached=True)
                for i in parse_table(v):
                    if not i[5] or not is_mac(i[5]):
                        continue
                    found = False
                    for m in macs:
                        if m == i[5]:
                            found = True
                            break
                    if not found:
                        macs.append(i[5])
        if macs:
            macs.sort()
            return [
                {"first_chassis_mac": f, "last_chassis_mac": t}
                for f, t in self.macs_to_ranges(macs)
            ]

        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
