# ---------------------------------------------------------------------
# SKS.SKS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import SKSSKSProfile


class Script(BaseGetChassisID[SKSSKSProfile]):
    name = "SKS.SKS.get_chassis_id"
    cache = True

    always_prefer = "S"

    rx_mac = re.compile(r"^(?:System|Base ethernet) MAC Address:\s+(?P<mac>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        try:
            c = self.cli("show system", cached=True)
        except self.CLISyntaxError:
            c = self.cli("show version", cached=True)
        match = self.rx_mac.search(c)
        if not match:
            c = self.cli("show system unit 1 ", cached=True)
            match = self.ensure_search(self.rx_mac, c)
        return {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
