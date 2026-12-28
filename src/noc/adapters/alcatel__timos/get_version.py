# ----------------------------------------------------------------------
# Alcatel.TIMOS.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlcatelTIMOSProfile


class Script(BaseGetVersion[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_version"
    cache = True

    rx_sys = re.compile(r"System Type\s+:\s+(?P<platform>.+?)$", re.MULTILINE | re.DOTALL)
    rx_ver = re.compile(r"System Version\s+:\s+(?P<version>.+?)$", re.MULTILINE | re.DOTALL)

    CHASSIS_TYPES = {
        2: "7750 SR-12",
        4: "7750 SR-4",
        5: "7750 SR-1",
        6: "7750 SR-7",
        14: "7750 SR-12e",
        37: "7750 SR-14s",
        39: "7750 SR-1",
        44: "7750 SR-7s",
        46: "7750 SR-1s",
        47: "7750 SR-2s",
    }

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.6527.3.1.2.2.1.3.1.4", cached=True):
            platform = self.CHASSIS_TYPES[v]
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.6527.3.1.2.1.19.1.5", cached=True):
            version = v
        return {
            "vendor": "Alcatel",
            "platform": platform,
            "version": version,
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show system information")
        match_sys = self.ensure_search(self.rx_sys, v)
        match_ver = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Alcatel",
            "platform": match_sys.group("platform"),
            "version": match_ver.group("version"),
        }
