# ---------------------------------------------------------------------
# AlliedTelesis.AT8500.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlliedTelesisAT8500Profile


class Script(BaseGetVersion[AlliedTelesisAT8500Profile]):
    name = "AlliedTelesis.AT8500.get_version"
    cache = True
    rx_ver = re.compile(
        r"^Model Name \.+ (?P<platform>AT[/\w-]+).+^Application \.+ ATS62 v(?P<version>[\d.]+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        if self.has_snmp():
            with suppress(TimeoutError):
                pl = self.snmp.get("1.3.6.1.4.1.207.8.17.1.3.1.6.1")
                ver = self.snmp.get("1.3.6.1.4.1.207.8.17.1.3.1.5.1")
                return {"vendor": "Allied Telesis", "platform": pl, "version": ver.lstrip("v")}
        v = self.cli("show system")
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Allied Telesis",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
