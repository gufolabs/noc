# ---------------------------------------------------------------------
# Rotek.RTBSv1.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mib import mib

from .profile import RotekRTBSv1Profile


class Script(BaseGetChassisID[RotekRTBSv1Profile]):
    name = "Rotek.RTBSv1.get_chassis_id"
    cache = True
    always_prefer = "S"

    rx_iface = re.compile(r"^\s*WAN:\s+(?P<ifname>br\d+)", re.MULTILINE)
    rx_mac = re.compile(r"^\s*br\d+ mac:\s+(?P<mac>\S+)", re.MULTILINE)

    SNMP_GETNEXT_OIDS = {"SNMP": [mib["IF-MIB::ifPhysAddress"]]}

    def execute_cli(self, **kwargs: Any):
        try:
            c = self.cli("show interface list")
        except self.CLISyntaxError as e:
            msg = "Not support getting information by CLI"
            raise NotImplementedError(msg) from e
        match = self.ensure_search(self.rx_iface, c)
        ifname = match.group("ifname")
        c = self.cli(f"show interface {ifname} mac")
        match = self.ensure_search(self.rx_mac, c)
        return [{"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}]
