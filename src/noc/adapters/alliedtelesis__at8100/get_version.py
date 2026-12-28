# ---------------------------------------------------------------------
# AlliedTelesis.AT8100.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlliedTelesisAT8100Profile


class Script(BaseGetVersion[AlliedTelesisAT8100Profile]):
    name = "AlliedTelesis.AT8100.get_version"
    cache = True

    rx_plat = re.compile(
        r"^Base\s+(?P<platform>AT-\d\d\S+)( V\d)?\s+(?P<hardware>\S+)\s+(?P<serial>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_boot = re.compile(r"^Bootloader version\s+:\s+(?P<bootprom>\S+)\s*\n", re.MULTILINE)
    rx_version = re.compile(r"^Software version\s+:\s+(?P<version>\S+)\s*\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show system")
        match1 = self.ensure_search(self.rx_plat, v)
        match2 = self.ensure_search(self.rx_boot, v)
        match3 = self.ensure_search(self.rx_version, v)

        return {
            "vendor": "Allied Telesis",
            "platform": match1.group("platform"),
            "version": match3.group("version"),
            "attributes": {
                "Boot PROM": match2.group("bootprom"),
                "HW version": match1.group("hardware"),
                "Serial Number": match1.group("serial"),
            },
        }
