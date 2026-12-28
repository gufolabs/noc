# ---------------------------------------------------------------------
# HP.ProCurve9xxx.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HPProCurve9xxxProfile


class Script(BaseGetVersion[HPProCurve9xxxProfile]):
    name = "HP.ProCurve9xxx.get_version"
    cache = True

    rx_sw_ver = re.compile(r"SW:\sVersion\s(?P<version>\S+)", re.MULTILINE | re.DOTALL)
    rx_hw_ver = re.compile(r"HW:\sProCurve\s(?P<version>\S+)", re.MULTILINE | re.DOTALL)
    rx_snmp_ver = re.compile(
        r"ProCurve\s+\S+\s+\S+\s(?P<platform>\S+)\,\s+\S+\s+Version\s+(?P<version>\S+).+$"
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        if self.has_snmp():
            with suppress(TimeoutError):
                v = self.snmp.get("1.3.6.1.2.1.1.1.0")  # sysDescr.0
                match = self.ensure_search(self.rx_snmp_ver, v)
                return {
                    "vendor": "HP",
                    "platform": match.group("platform"),
                    "version": match.group("version"),
                }

        # Get version
        v = self.cli("show version", cached=True)
        match1 = self.ensure_search(self.rx_sw_ver, v)
        match2 = self.ensure_search(self.rx_hw_ver, v)
        return {
            "vendor": "HP",
            "platform": match2.group("version"),
            "version": match1.group("version"),
        }
