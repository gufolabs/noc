# ---------------------------------------------------------------------
# Planar.SDO3000.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import PlanarSDO3000Profile


class Script(BaseGetChassisID[PlanarSDO3000Profile]):
    name = "Planar.SDO3000.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^\s+MAC Address:\s+(?P<mac>\S+)$", re.MULTILINE)

    def execute_snmp(self, **kwargs):
        try:
            # PLANAR-sdo3002-MIB::macAddress
            mac = self.snmp.get("1.3.6.1.4.1.32108.1.7.1.4.0")
            return [{"first_chassis_mac": mac, "last_chassis_mac": mac}]
        except self.snmp.TimeOutError as e:
            raise self.NotSupportedError from e

    def execute_cli(self, **kwargs):
        cmd = self.cli("1")  # Enter Identification menu
        match = self.rx_mac.search(cmd)
        if match:
            mac = match.group("mac")
        else:
            raise self.NotSupportedError
        return [{"first_chassis_mac": mac, "last_chassis_mac": mac}]
