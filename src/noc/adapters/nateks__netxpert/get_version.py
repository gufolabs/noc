# ---------------------------------------------------------------------
# Nateks.NetXpert.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import NateksNetXpertProfile


class Script(BaseGetVersion[NateksNetXpertProfile]):
    name = "Nateks.NetXpert.get_version"
    cache = True

    rx_ver = re.compile(
        r".*Series Software, Version (?P<version>[\S\s]*)\, RELEASE SOFTWARE", re.MULTILINE
    )
    rx_boot = re.compile(
        r".*ROM: System Bootstrap, Version (?P<bootrom>\d+\.\d+\.\d+).*", re.MULTILINE
    )
    rx_sn = re.compile(r"Serial num:(?P<sn>[^ ,]+),.*\n", re.MULTILINE)
    rx_plat = re.compile(r"Nateks (?P<platform>.*) RISC", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        version = match.group("version")
        match = self.ensure_search(self.rx_boot, v)
        bootrom = match.group("bootrom")
        match = self.ensure_search(self.rx_sn, v)
        sn = match.group("sn")
        match = self.ensure_search(self.rx_plat, v)
        platform = match.group("platform")

        return {
            "vendor": "Nateks",
            "platform": platform,
            "version": version,
            "attributes": {"Boot PROM": bootrom, "Serial Number": sn},
        }
