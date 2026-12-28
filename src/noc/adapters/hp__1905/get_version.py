# ---------------------------------------------------------------------
# HP.1905.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HP1905Profile


class Script(BaseGetVersion[HP1905Profile]):
    name = "HP.1905.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                plat = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                plat = plat.split(" ")
                platform = plat[1]
                vendor = plat[0]
                version = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.9.1", cached=True)
                bootprom = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.10.1", cached=True)
                hardware = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.8.1", cached=True)
                serial = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.11.1", cached=True)
                return {
                    "vendor": vendor,
                    "platform": platform,
                    "version": version,
                    "attributes": {
                        "Boot PROM": bootprom,
                        "HW version": hardware,
                        "Serial Number": serial,
                    },
                }

        # Fallback to CLI
        msg = "Not implemented"
        raise Exception(msg)
