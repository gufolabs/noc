# ----------------------------------------------------------------------
# BDCOM.IOS.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import BDCOMIOSProfile


class Script(BaseGetVersion[BDCOMIOSProfile]):
    name = "BDCOM.IOS.get_version"
    cache = True

    rx_platform = re.compile(r"product_ID\s*:\s*(?P<platform>\d+)")
    rx_version = re.compile(r"Software, Version (?P<version>\S+ Build \d+)")
    rx_bootprom = re.compile(r"ROM: System Bootstrap, Version (?P<bootprom>\S+),")
    rx_serial = re.compile(r"Serial num\s*:\s*(?P<serial>\S+)")
    rx_hardware = re.compile(r"hardware version\s*:\s*(?P<hardware>\S+)")

    platforms = {
        "347": "S2210PB",
        "455": "S3900-48M6X",
        "458": "S2928EF",
        "423": "S2528-C",
    }

    def execute(self, **kwargs: Any) -> GetVersion:
        c = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_platform, c)
        platform = self.platforms[match.group("platform")]
        match = self.ensure_search(self.rx_version, c)
        version = match.group("version")
        match = self.ensure_search(self.rx_bootprom, c)
        bootprom = match.group("bootprom")
        match = self.ensure_search(self.rx_serial, c)
        serial = match.group("serial")
        serial = serial.strip(",")
        match = self.ensure_search(self.rx_hardware, c)
        hardware = match.group("hardware")
        return {
            "vendor": "BDCOM",
            "platform": platform,
            "version": version,
            "attributes": {"Boot PROM": bootprom, "HW version": hardware, "Serial Number": serial},
        }
