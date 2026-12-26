# ---------------------------------------------------------------------
# HP.Comware.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import HPComwareProfile


class Script(BaseGetChassisID[HPComwareProfile]):
    name = "HP.Comware.get_chassis_id"
    cache = True

    always_prefer = "S"

    rx_id = re.compile(r"^\s*MAC_ADDRESS\s+:\s+(?P<id>\S+)", re.IGNORECASE | re.MULTILINE)

    def execute_cli(self, **kwargs):
        match = self.ensure_search(self.rx_id, self.cli("display device manuinfo", cached=True))
        mac = match.group("id")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
