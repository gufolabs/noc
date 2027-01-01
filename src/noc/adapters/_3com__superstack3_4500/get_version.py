# ----------------------------------------------------------------------
# 3Com.SuperStack3_4500.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import _3ComSuperStack34500Profile


class Script(BaseGetVersion[_3ComSuperStack34500Profile]):
    name = "3Com.SuperStack3_4500.get_version"
    cache = True

    rx_version = re.compile(
        r"^SuperStack 3 Switch (?P<platform>\S+).+Software Version (?P<version>.+)$",
        re.MULTILINE,
    )
    rx_version2 = re.compile(
        r"Switch (?P<platform>\S+).+Software Version 3Com OS (?P<version>.+)$",
        re.MULTILINE,
    )
    rx_dev = re.compile(
        r"0\s+0\s+\d+\s+(?P<hardware>\S+)\s+\S+\s+\S+\s+(?P<bootprom>\S+)", re.MULTILINE
    )
    rx_dev2 = re.compile(
        r"0\s+\d+\s+(?P<hardware>\S+)\s+\S+\s+\S+\s+(?P<bootprom>\S+)", re.MULTILINE
    )
    rx_serial = re.compile(r"^\s+Product serial number: (?P<serial>\S)\s+\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("display version", cached=True)
        match = self.rx_version.search(v)
        if not match:
            match = self.ensure_search(self.rx_version2, v)
        v = self.cli("display device", cached=True)
        match1 = self.rx_dev.search(v)
        if not match1:
            match1 = self.ensure_search(self.rx_dev2, v)
        r = {
            "vendor": "3Com",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Boot PROM": match1.group("bootprom"),
                "HW version": match1.group("hardware"),
            },
        }
        with suppress(self.CLISyntaxError):
            v = self.cli("display device manuinfo", cached=True)
            match = self.rx_serial.search(v)
            if match:
                r["attributes"]["Serial Number"] = match.group("serial")
        return cast("GetVersion", r)
