# ---------------------------------------------------------------------
# Polygon.IOS.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import PolygonIOSProfile


class Script(BaseGetVersion[PolygonIOSProfile]):
    name = "Polygon.IOS.get_version"
    cache = True

    rx_ver = re.compile(
        r"^(?P<platform>\S+\s\S+)\n.+,\s(?:Version:)?\s(?P<version>\S+\s\S+).+\n.+\n.+\n(?:System image file is)"
        r"?\s(?P<image><.+>)",
        re.MULTILINE,
    )
    rx_bootrom = re.compile(r"(?:[Bb]ootrom\s[Vv]ersion\s:)\s\s(?P<bootrom>\S+)")
    rx_sern = re.compile(r"^Serial Number\s+:\s(?P<ser_n>\d+)", re.MULTILINE)

    def execute_cli(self, **kwargs) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        match1 = self.ensure_search(self.rx_bootrom, v)
        platform = match.group("platform")
        bootrom = match1.group("bootrom")
        s = ""
        try:
            match2 = self.rx_sern.search(self.cli("show serial number"))
            if match2:
                s = match2.group("ser_n")
        except self.CLISyntaxError:
            if self.has_snmp():
                s = self.snmp.get("1.3.6.1.4.1.14885.1001.6004.1.3.1.11.0.0.1")
        r = {
            "vendor": "Polygon",
            "platform": platform,
            "version": match.group("version"),
            "attributes": {"image": match.group("image")},
        }
        if bootrom:
            r["attributes"]["Boot PROM"] = bootrom
        if s:
            r["attributes"]["Serial Number"] = s
        return cast("GetVersion", r)
