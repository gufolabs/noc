# ----------------------------------------------------------------------
# Alcatel.AOS.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AlcatelAOSProfile


class Script(BaseGetVersion[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_version"
    cache = True

    rx_sys = re.compile(
        r"Module in slot.+?Model.*?Name:\s+(?P<platform>.+?),$", re.MULTILINE | re.DOTALL
    )
    rx_ver = re.compile(r"System.*?Description:\s+(?P<version>.+?)\s", re.MULTILINE | re.DOTALL)
    rx_ser = re.compile(r"Serial Number:\s+(?P<serial>.+?),$", re.MULTILINE | re.DOTALL)
    rx_ver1 = re.compile(
        r"System.*?Description:\s+Alcatel-Lucent\s+(?P<ver1>\S+)\s+(?P<version>\S+)\s",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show ni")
        match_sys = self.ensure_search(self.rx_sys, v)
        match_serial = self.ensure_search(self.rx_ser, v)
        v = self.cli("show system")
        match = self.ensure_search(self.rx_ver, v)
        version = match.group("version")
        if version == "Alcatel-Lucent":
            match = self.ensure_search(self.rx_ver1, v)
            version = match.group("version")
            if version.endswith(","):
                version = match.group("ver1")
        return {
            "vendor": "Alcatel",
            "platform": match_sys.group("platform"),
            "version": version,
            "attributes": {"Serial Number": match_serial.group("serial")},
        }
