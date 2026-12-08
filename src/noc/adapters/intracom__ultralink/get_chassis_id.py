# ---------------------------------------------------------------------
# Intracom.UltraLink.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import IntracomUltraLinkProfile


class Script(BaseGetChassisID[IntracomUltraLinkProfile]):
    name = "Intracom.UltraLink.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"(?:MAC|mac)\s?[Aa]ddress : (?P<mac>\S+)")

    def execute_cli(self, **kwargs):
        macs = []
        cli = self.cli("get system mng")
        macs.extend(match.group("mac") for match in self.rx_mac.finditer(cli))
        cli = self.cli("get ethernet state")
        macs.extend(match.group("mac") for match in self.rx_mac.finditer(cli))

        return [
            {"first_chassis_mac": fmac, "last_chassis_mac": lmac}
            for fmac, lmac in self.macs_to_ranges(macs)
        ]
