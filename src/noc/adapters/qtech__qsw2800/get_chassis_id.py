# ---------------------------------------------------------------------
# Qtech.QSW2800.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import QtechQSW2800Profile


class Script(BaseGetChassisID[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_chassis_id"
    cache = True
    always_prefer = "S"

    rx_mac = re.compile(r"^\s*\S+\s+MAC\s+(?P<mac>\S+)$", re.MULTILINE | re.IGNORECASE)
    rx_mac_old = re.compile(r"^\d+\s+(?P<mac>\S+)\s+\S+\s+\S+\s+CPU$", re.MULTILINE | re.IGNORECASE)

    def execute_cli(self, **kwargs: Any):
        macs = []
        if self.is_support_mac_version:
            cmd = self.cli("show version", cached=True)
            macs.extend(match.group("mac") for match in self.rx_mac.finditer(cmd))
        if not macs:
            # If not SystemID in version command
            cmd = self.cli("show mac-address-table static")
            macs += self.rx_mac_old.findall(cmd)
            # For old NOC. In new collected on interface discovery
            # iface_cmd = self.cli("show interface | i address is")
            # iface_match = iface_cmd.splitlines()[0].split()[-1]

        return [
            {"first_chassis_mac": f, "last_chassis_mac": t}
            for f, t in self.macs_to_ranges(sorted(macs))
        ]
