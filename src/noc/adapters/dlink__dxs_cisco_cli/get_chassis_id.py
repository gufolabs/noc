# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetChassisID[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_chassis_id"
    rx_ver = re.compile(
        r"^Hardware is\s+VLAN, address is (?P<id>\S+)\s+", re.IGNORECASE | re.MULTILINE
    )
    rx_mac = re.compile(r"^\s+Chassis\s+ID\s+:\s+(?P<mac>\S+)", re.IGNORECASE | re.MULTILINE)
    rx_vlan_int = re.compile(r"^VLAN (?P<vlan_id>\d+)\s+", re.IGNORECASE | re.MULTILINE)

    def execute(self, **kwargs: Any):
        macs = []
        match = self.ensure_search(self.rx_mac, self.cli("show lldp local-information global"))
        macs = [match.group("mac")]
        try:
            v = self.cli("show ip interface brief")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for match in self.rx_vlan_int.finditer(v):
            vlan_id = match.group("vlan_id")
            c = f"show interface vlan {vlan_id} | include Hardware"
            match2 = self.ensure_search(self.rx_ver, self.cli(c))
            m = match2.group("id")
            if m not in macs:
                macs.append(m)
        macs.sort()
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
