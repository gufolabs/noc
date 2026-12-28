# ---------------------------------------------------------------------
# Vyatta.Vyatta.get_version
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
from noc.core.mib import mib

from .profile import VyattaVyattaProfile


class Script(BaseGetVersion[VyattaVyattaProfile]):
    name = "Vyatta.Vyatta.get_version"
    cache = True

    rx_ver = re.compile(r"^Version:\s+(?P<version>(?:VyOS )?\S+)", re.MULTILINE)
    rx_snmp_ver = re.compile(r"^Vyatta\s+(?P<version>(?:VyOS )?\S+)$")

    def execute(self, **kwargs: Any) -> GetVersion:
        version = None
        if self.has_snmp():
            with suppress(TimeoutError):
                # Fallback to CLI
                v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0])
                match = self.ensure_match(self.rx_snmp_ver, v)
                version = match.group("version")

        if not version:
            v = self.cli("show version")
            match = self.ensure_search(self.rx_ver, v)
            version = match.group("version")

        if "VyOS" in version:
            vendor, version = version.split(" ")
            platform = "VyOS"
        else:
            vendor = "Vyatta"
            platform = "VC"
        return {"vendor": vendor, "platform": platform, "version": version}
