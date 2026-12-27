# ---------------------------------------------------------------------
# Huawei.MA5300.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import HuaweiMA5300Profile


class Script(BaseGetChassisID[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_chassis_id"
    reuse_cli_session = False

    rx_mac = re.compile(
        r"^\s*The bridge has priority \d+, MAC address:\s+(?P<mac>\S+)", re.MULTILINE
    )

    def execute(self, **kwargs: Any):
        v = self.cli("show spanning-tree")
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
