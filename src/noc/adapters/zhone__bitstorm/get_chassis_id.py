# ---------------------------------------------------------------------
# Zhone.Bitstorm.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC

from .profile import ZhoneBitstormProfile


class Script(BaseGetChassisID[ZhoneBitstormProfile]):
    name = "Zhone.Bitstorm.get_chassis_id"
    cache = True

    rx_ver = re.compile(
        r"^FW Rev\s*(?P<version>\S+)\n"
        r"^Model\s*(?P<platform>\S+)\n"
        r"^Serial Number\s*(?P<serial>\S+)\n"
        r"^MAC Address Eth1\s*(?P<mac1>\S+)\n"
        r"^MAC Address Eth2\s*(?P<mac2>\S+)\n",
        re.MULTILINE | re.IGNORECASE,
    )
    rx_mac = re.compile(
        r"^MAC Address\s+(?P<mac>\S+)\s*\n^MAC Address block size\s+(?P<count>\d+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any):
        v = self.cli("show system information", cached=True)
        match = self.rx_ver.search(v)
        if match:
            return {
                "first_chassis_mac": match.group("mac1"),
                "last_chassis_mac": match.group("mac2"),
            }
        if "Paradyne DSLAM" in v or "Zhone DSLAM" in v:
            v = self.cli("show slot-information", cached=True)
            match = self.ensure_search(self.rx_mac, v)
            base = match.group("mac")
            count = int(match.group("count"))
            return [{"first_chassis_mac": base, "last_chassis_mac": MAC(base).shift(count - 1)}]
        return {}
