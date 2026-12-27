# ---------------------------------------------------------------------
# Juniper.JUNOSe.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import JuniperJUNOSeProfile


class Script(BaseGetVersion[JuniperJUNOSeProfile]):
    name = "Juniper.JUNOSe.get_version"
    cache = True

    rx_ver = re.compile(
        r"Juniper\s+(Edge Routing Switch )?(?P<platform>.+?)$.+"
        r"Version\s+(?P<version>.+?)\s*\[BuildId (?P<build>\d+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_snmp_ver = re.compile(
        r"Juniper Networks, Inc.\s+(?P<platform>\S+).+?SW Version\s:"
        r"\s\((?P<version>[A-Za-z0-9\- \.\[\]]+)\)"
    )

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr.0"], cached=True)
        match = self.rx_snmp_ver.search(v)
        if match is None:
            raise self.snmp.TimeOutError
        return {
            "vendor": "Juniper",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        match = self.ensure_search(self.rx_ver, v.replace(":", ""))
        return {
            "vendor": "Juniper",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {"Build": match.group("build")},
        }
