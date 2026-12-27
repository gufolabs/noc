# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetChassisID[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^System MAC Address: (?P<mac>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any):
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
