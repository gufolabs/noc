# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_version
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

from .profile import BrocadeCERADVProfile


class Script(BaseGetVersion[BrocadeCERADVProfile]):
    """
    Brocade.CER-ADV.get_version
    """

    name = "Brocade.CER-ADV.get_version"
    rx_sw_ver = re.compile("IronWare\\s:\\sVersion\\s(?P<version>\\S+)", re.MULTILINE | re.DOTALL)
    rx_hw_ver = re.compile("System:\\sNetIron\\s(?P<version>\\S+)", re.MULTILINE | re.DOTALL)
    rx_snmp_ver = re.compile(
        "Brocade\\sNetIron\\s(?P<platform>\\S+)\\,.*Version\\s+V(?P<version>\\S+).+$"
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        if self.has_snmp():
            with suppress(TimeoutError):
                v = self.snmp.get("1.3.6.1.2.1.1.1.0")
                match = self.ensure_search(self.rx_snmp_ver, v)
                return {
                    "vendor": "Brocade",
                    "platform": match.group("platform"),
                    "version": match.group("version"),
                }

        v = self.cli("show version")
        match1 = self.ensure_search(self.rx_sw_ver, v)
        match2 = self.ensure_search(self.rx_hw_ver, v)
        return {
            "vendor": "Brocade",
            "platform": match2.group("version"),
            "version": match1.group("version"),
        }
