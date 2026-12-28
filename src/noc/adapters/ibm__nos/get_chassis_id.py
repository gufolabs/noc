# ---------------------------------------------------------------------
# IBM.NOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import IBMNOSProfile


class Script(BaseGetChassisID[IBMNOSProfile]):
    name = "IBM.NOS.get_chassis_id"
    cache = True

    #
    # IBM Flex System Ethernet I/O modules
    # Single chassis mac
    #
    rx_small = re.compile(r"^MAC address\:\s+(?P<mac>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show version")
        match = self.ensure_search(self.rx_small, v)
        base = match.group("mac")
        return [{"first_chassis_mac": base, "last_chassis_mac": base}]
