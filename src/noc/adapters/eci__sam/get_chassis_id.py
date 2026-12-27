# ---------------------------------------------------------------------
# ECI.SAM.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ECISAMProfile


class Script(BaseGetChassisID[ECISAMProfile]):
    name = "ECI.SAM.get_chassis_id"
    reuse_cli_session = False
    keep_cli_session = False
    cache = True

    rx_mac1 = re.compile(
        r"^\s*OUTBAND\s+\|\s(?P<mac1>\S+)\n\s*INBAND\s+\|\s(?P<mac2>\S+)$", re.MULTILINE
    )
    rx_mac2 = re.compile(r"^\s*(?:[\S ]+)\s+\s(?P<mac>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any):
        cmd = self.cli("MACREAD")
        match = self.rx_mac1.search(cmd)
        if match:
            fmac = match.group("mac1")
            lmac = match.group("mac2")
        else:
            match = self.ensure_search(self.rx_mac2, cmd)
            fmac = match.group("mac")
            lmac = fmac
        return [{"first_chassis_mac": fmac, "last_chassis_mac": lmac}]
