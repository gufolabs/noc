# ---------------------------------------------------------------------
# Eltex.LTP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexLTPProfile


class Script(BaseGetVersion[EltexLTPProfile]):
    name = "Eltex.LTP.get_version"
    cache = True

    rx_platform = re.compile(
        r"^\s*TYPE:\s+(?P<platform>\S+)\s*\n"
        r"^\s*HW_revision:\s+(?P<hardware>\S+)\s*\n"
        r"^\s*SN:\s+(?P<serial>\S+)",
        re.MULTILINE,
    )

    rx_version = re.compile(
        r"^Eltex (?P<platform>\S+) software version (?P<version>\S+\s+build\s+\d+)\s*"
    )

    def execute_snmp(self, **kwargs) -> GetVersion:
        v = self.snmp.get("1.3.6.1.4.1.35265.1.22.1.1.6.0")
        match = self.ensure_search(self.rx_version, v)
        platform = match.group("platform")
        version = match.group("version")
        hardware = self.snmp.get("1.3.6.1.4.1.35265.1.22.1.1.8.0")
        serial = self.snmp.get("1.3.6.1.4.1.35265.1.22.1.18.4.0")
        return {
            "vendor": "Eltex",
            "platform": platform,
            "version": version,
            "attributes": {"HW version": hardware, "Serial Number": serial},
        }

    def execute_cli(self, **kwargs) -> GetVersion:
        try:
            plat = self.cli("show system environment", cached=True)
        except self.CLISyntaxError as e:
            raise NotImplementedError from e
        match = self.ensure_search(self.rx_platform, plat)
        platform = match.group("platform")
        hardware = match.group("hardware")
        serial = match.group("serial")

        ver = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_version, ver)
        if platform:
            platform = match.group("platform")
        version = match.group("version")

        return {
            "vendor": "Eltex",
            "platform": platform,
            "version": version,
            "attributes": {"HW version": hardware, "Serial Number": serial},
        }
