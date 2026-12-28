# ---------------------------------------------------------------------
# BDCOM.xPON.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import BDCOMxPONProfile


class Script(BaseGetVersion[BDCOMxPONProfile]):
    name = "BDCOM.xPON.get_version"
    cache = True

    rx_ver = re.compile(
        r"BDCOM\S+\s+(?P<platform>\S+)\s+\S+\s+Version\s+(?P<version>\S+)\s"
        r"Build\s(?P<build>\d+).+System Bootstrap,\s*Version\s(?P<boot>\S+),"
        r"\s*Serial num:(?P<serial>\d+)",
        re.MULTILINE | re.DOTALL,
    )

    # todo: add hardware ver for P3310C, P3608 (snmp output need)
    # rx_hver = re.compile(r"^hardware version:(?:V|)(?P<hversion>\S+)", re.MULTILINE)

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr.0"], cached=True)
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "BDCOM",
            "platform": match.group("platform"),
            "version": f"{match.group('version')}, {match.group('build')}",
            "attributes": {
                "Build": match.group("build"),
                "Boot PROM": match.group("boot"),
                "Serial Number": match.group("serial"),
            },
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.rx_ver.search(v)
        if match:
            return {
                "vendor": "BDCOM",
                "platform": match.group("platform"),
                "version": f"{match.group('version')}, {match.group('build')}",
                "attributes": {
                    "Build": match.group("build"),
                    "Boot PROM": match.group("boot"),
                    "Serial Number": match.group("serial"),
                },
            }
        raise self.NotSupportedError
