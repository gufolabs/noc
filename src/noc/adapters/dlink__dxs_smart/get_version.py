# ---------------------------------------------------------------------
# DLink.DxS_Smart.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import DLinkDxSSmartProfile


class Script(BaseGetVersion[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.get_version"
    cache = True

    rx_ver = re.compile(
        r"system hardware version\s+:\s*(?P<hardware>\S+).+"
        r"system firmware version\s+:\s*(?P<version>\S+).+"
        r"system boot( prom)? version\s+:\s*(?P<bootprom>\S+).+"
        r"(system protocol version\s+:\s+(?P<protover>\S+).+)?"
        r"system serial number\s+:\s*(?P<serial>\S+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    rx_snmp_ver = re.compile(r"^(?:WS6-)?(?P<platform>\S+)\s*")

    def execute(self, **kwargs: Any) -> GetVersion:
        r = {"vendor": "DLink"}
        try:
            v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
            match = self.ensure_search(self.rx_snmp_ver, v)
            r["platform"] = match.group("platform")
        except TimeoutError as e:
            raise self.NotSupportedError from e
        try:
            s = self.cli("show switch", cached=True)
            match = self.ensure_search(self.rx_ver, s)
            r.update(
                {
                    "version": match.group("version"),
                    "attributes": {
                        "Boot PROM": match.group("bootprom"),
                        "HW version": match.group("hardware"),
                        "Serial Number": match.group("serial"),
                    },
                }
            )
            return cast("GetVersion", r)
        except Exception as e:
            raise self.NotSupportedError from e
