# ---------------------------------------------------------------------
# IBM.NOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import IBMNOSProfile


class Script(BaseGetVersion[IBMNOSProfile]):
    name = "IBM.NOS.get_version"
    cache = True

    rx_ver = re.compile(
        r"Software Version\s+(?P<version>\S+)\s\(\w+\s(?P<image>\S+)\)", re.MULTILINE
    )

    rx_ser = re.compile(r"Serial Number\s+\:\s+(?P<serial>\S+)", re.MULTILINE)

    rx_pla = re.compile(r"^IBM\s.*(?P<platform>(EN|CN|SI|G)\d{4}\w?)\s+", re.MULTILINE)

    def execute_snmp(self, **kwargs: Any) -> GetVersion | None:
        with suppress(TimeoutError):
            p = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)  # sysDescr.0
            match = self.ensure_search(self.rx_pla, p)
            platform = match.group("platform")
            version = self.snmp.get(
                "1.3.6.1.2.1.47.1.1.1.1.10.1", cached=True
            )  # entPhysicalSoftwareRev.1
            image = self.snmp.get("1.3.6.1.2.1.25.4.2.1.2.1", cached=True)  # hrSWRunName.1
            serial = self.snmp.get(
                "1.3.6.1.2.1.47.1.1.1.1.11.1", cached=True
            )  # entPhysicalSerialNum.1
            return {
                "vendor": "IBM",
                "platform": platform,
                "version": version,
                "image": image,
                "attributes": {"Serial Number": serial},
            }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version | exclude Temp", cached=True)
        match1 = self.ensure_search(self.rx_pla, v)
        match2 = self.ensure_search(self.rx_ver, v)
        match3 = self.ensure_search(self.rx_ser, v)

        platform = match1.group("platform")
        version = match2.group("version")
        image = match2.group("image")
        serial = match3.group("serial")

        return {
            "vendor": "IBM",
            "platform": platform,
            "version": version,
            "image": image,
            "attributes": {"Serial Number": serial},
        }
