# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetVersion[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_version"
    cache = True

    rx_ver = re.compile(
        r"^\s*(?P<unit>\d+)\s+(?P<platform>D\S+)\s+H/W:(?P<hardware>\S+)\s*\n"
        r"^\s+Bootloader:(?P<bootprom>\S+)\s*\n"
        r"^\s+Runtime:(?P<version>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_serial = re.compile(r"^\s*(?P<unit>\d+)\s+(?P<serial>\S+)\s+ok\s+\S+\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        r = {
            "vendor": "DLink",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Boot PROM": match.group("bootprom"),
                "HW version": match.group("hardware"),
            },
        }
        v = self.cli(f"show unit {match.group('unit')} | include ok", cached=True)
        match = self.rx_serial.search(v)
        if match:
            r["attributes"]["Serial Number"] = match.group("serial")
        return cast("GetVersion", r)
