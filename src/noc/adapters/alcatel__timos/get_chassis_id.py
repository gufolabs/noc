# ----------------------------------------------------------------------
# Alcatel.TIMOS.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import AlcatelTIMOSProfile


class Script(BaseGetChassisID[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_chassis_id"
    cache = True

    SNMP_GETNEXT_OIDS = {"SNMP": ["1.3.6.1.4.1.6527.3.1.2.2.1.3.1.15"]}

    rx_id = re.compile(r"^\s*Base MAC address\s*:\s*(?P<id>\S+)\n", re.IGNORECASE | re.MULTILINE)

    def execute_cli(self, **kwargs: Any):
        r = []
        v = self.cli("show chassis")
        match = self.ensure_search(self.rx_id, v)
        r.append({"first_chassis_mac": match.group("id"), "last_chassis_mac": match.group("id")})
        with suppress(self.CLISyntaxError):
            v = self.cli("show card detail")
            r.extend(
                {"first_chassis_mac": match.group("id"), "last_chassis_mac": match.group("id")}
                for match in self.rx_id.finditer(v)
            )
        return r
