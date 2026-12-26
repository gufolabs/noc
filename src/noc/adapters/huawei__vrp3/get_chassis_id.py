# ---------------------------------------------------------------------
# Huawei.VRP3.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import HuaweiVRP3Profile


class Script(BaseGetChassisID[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_chassis_id"
    rx_mac = re.compile(r"^\s*MAC address:\s+(?P<mac>\S+)")

    def execute_cli(self, **kwargs):
        try:
            match = self.ensure_search(self.rx_mac, self.cli("show atmlan mac-address"))
        except self.CLISyntaxError as e:
            raise NotImplementedError from e
        mac = match.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
