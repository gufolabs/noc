# ----------------------------------------------------------------------
# Alcatel.7324RU.get_config
# Author: scanbox@gmail.com
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import Alcatel7324RUProfile


class Script(BaseGetVersion[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_version"
    cache = True

    rx_sys = re.compile(r"Model\s*:\s*(?P<platform>.+?)\s*$", re.MULTILINE | re.DOTALL)
    rx_ver = re.compile(r".+?version\s*:\s*(?P<version>.+?)\s+\|", re.MULTILINE | re.DOTALL)
    rx_boot_ver = re.compile(r"Bootbase version: (?P<bootprom>\S+)")
    rx_hw_ver = re.compile(r"Hardware version: (?P<hw_version>\S+)")
    rx_serial = re.compile(r"Serial number: (?P<serial>\S+)")

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("sys info show", cached=True)
        match_sys = self.ensure_search(self.rx_sys, v)
        match_ver = self.ensure_search(self.rx_ver, v)
        r = {
            "vendor": "Alcatel",
            "platform": match_sys.group("platform"),
            "version": match_ver.group("version"),
            "attributes": {},
        }
        match = self.rx_boot_ver.search(v)
        if match:
            r["attributes"]["Boot PROM"] = match.group("bootprom")
        match = self.rx_hw_ver.search(v)
        if match:
            r["attributes"]["HW version"] = match.group("hw_version")
        match = self.rx_serial.search(v)
        if match:
            r["attributes"]["Serial Number"] = match.group("serial")
        return cast("GetVersion", r)
