# ----------------------------------------------------------------------
# Juniper.EX2500.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import JuniperEX2500Profile


class Script(BaseGetChassisID[JuniperEX2500Profile]):
    name = "Juniper.EX2500.get_chassis_id"
    cache = True

    rx_mac = re.compile(
        r"^MAC Address:\s+(?P<mac1>\S+).*^Management Port MAC Address:\s+(?P<mac2>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any):
        v = self.cli("show sys-info", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        return {"first_chassis_mac": match.group("mac1"), "last_chassis_mac": match.group("mac2")}
