# ---------------------------------------------------------------------
# CData.xPON.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import CDataxPONProfile


class Script(BaseGetVersion[CDataxPONProfile]):
    name = "CData.xPON.get_version"
    cache = True

    rx_platf = re.compile(
        r"^\s+Device model\s+: (?P<platform>\S+)\n"
        r"^\s+Device MAC address\s+: (?P<mac>\S+)\n"
        r"^\s+Device serial-number\s+: (?P<serial>\S+)\n",
        re.MULTILINE,
    )
    rx_ver = re.compile(
        r"^\s+Hardware version\s+:\s+V?(?P<hardware>\S+)\n"
        r"^\s+Firmware version\s+:\s+V?(?P<version>\S+)\s+",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        p = self.cli("show device", cached=True)
        match = self.rx_platf.search(p)
        v = self.cli("show version", cached=True)
        match1 = self.ensure_search(self.rx_ver, v)
        if match:
            return {
                "vendor": "CData",
                "platform": match.group("platform"),
                "version": match1.group("version"),
                "attributes": {
                    "HW version": match1.group("hardware"),
                    "Serial Number": match.group("serial"),
                },
            }
        raise self.NotSupportedError
