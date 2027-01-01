# ----------------------------------------------------------------------
# Juniper.EX2500.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import JuniperEX2500Profile


class Script(BaseGetVersion[JuniperEX2500Profile]):
    name = "Juniper.EX2500.get_version"
    cache = True

    rx_platform = re.compile(r"Juniper Networks (?P<platform>\S+) .+ Switch")
    rx_version = re.compile(r"Software Version (?P<version>\S+), Boot Version (?P<bootprom>\S+),")
    rx_serial = re.compile(r"Serial Number:\s+(?P<serial>\S+)")
    rx_hardware = re.compile(r"Hardware Revision:\s+(?P<hardware>\S+)")

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show sys-info", cached=True)
        match = self.ensure_search(self.rx_platform, v)
        platform = match.group("platform")
        match = self.ensure_search(self.rx_version, v)
        r = {
            "vendor": "Juniper",
            "platform": platform,
            "version": match.group("version"),
            "attributes": {"Boot PROM": match.group("bootprom")},
        }
        match = self.rx_serial.search(v)
        if match:
            r["attributes"]["Serial Number"] = match.group("serial")
        match = self.rx_hardware.search(v)
        if match:
            r["attributes"]["HW version"] = match.group("hardware")
        return cast("GetVersion", r)
