# ---------------------------------------------------------------------
# 3Com.4500.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import _3Com4500Profile


class Script(BaseGetVersion[_3Com4500Profile]):
    name = "3Com.4500.get_version"
    cache = True

    rx_version_3Com = re.compile(r"^Switch \S+ \S+ Software Version (?P<version>.+)$", re.MULTILINE)
    rx_bootprom = re.compile(r"^Bootrom Version is\s+(?P<bootprom>\S+)$", re.MULTILINE)
    rx_hardware = re.compile(r"^.*Hardware Version is (?P<hardware>\S+)\s?$", re.MULTILINE)
    rx_platform = re.compile(r"^Switch (?P<platform>\S+ \S+) Software Version", re.MULTILINE)
    rx_serial = re.compile(r"^.*Product serial number:\s+(?P<serial>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        plat = self.cli("display version", cached=True)
        version = self.ensure_search(self.rx_version_3Com, plat)
        platform = self.ensure_search(self.rx_platform, plat)
        bootprom = self.ensure_search(self.rx_bootprom, plat)
        hardware = self.ensure_search(self.rx_hardware, plat)

        serial = self.cli("display device manuinfo", cached=True)
        serial = self.ensure_search(self.rx_serial, serial)

        return {
            "vendor": "3Com",
            "platform": platform.group("platform"),
            "version": version.group("version"),
            "attributes": {
                "Boot PROM": bootprom.group("bootprom"),
                "HW version": hardware.group("hardware"),
                "Serial Number": serial.group("serial"),
            },
        }
