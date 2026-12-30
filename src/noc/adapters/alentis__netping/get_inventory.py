# ---------------------------------------------------------------------
# Alentis.NetPing.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import AlentisNetPingProfile


class Script(BaseGetInventory[AlentisNetPingProfile]):
    name = "Alentis.NetPing.get_inventory"
    cache = True

    rx_snmp = re.compile(r"^(?P<platform>\S+), FW \S+$")

    rx_plat = re.compile(r"^var devname='(?P<platform>.+)';$", re.MULTILINE)

    rx_rev = re.compile(r"^var hwmodel=\d+;var hwver=(?P<revision>\d+);", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                ver = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                match = self.ensure_search(self.rx_snmp, ver)
                return cast(
                    "list[GetInventory]",
                    [
                        {
                            "type": "CHASSIS",
                            "number": "1",
                            "vendor": "Alentis",
                            "part_no": [match.group("platform")],
                        }
                    ],
                )

        # Fallback to HTTP
        response = self.http.get("/devname.cgi")
        match = self.ensure_search(self.rx_plat, response.body)
        platform = match.group("platform")
        match = self.ensure_search(self.rx_rev, response.body)
        revision = match.group("revision")

        data = self.profile.var_data(self, "/setup_get.cgi")

        return [
            {
                "type": "CHASSIS",
                "number": "1",
                "builtin": False,
                "vendor": "Alentis",
                "part_no": [platform],
                "revision": revision,
                "serial": data["serialnum"],
                "description": data["location"].encode("UTF8"),
            }
        ]
