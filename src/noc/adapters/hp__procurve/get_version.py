# ---------------------------------------------------------------------
# HP.ProCurve.get_version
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

from .profile import HPProCurveProfile


class Script(BaseGetVersion[HPProCurveProfile]):
    name = "HP.ProCurve.get_version"
    cache = True
    always_prefer = "S"

    rx_ver = re.compile(
        r"^(?:HP|ProCurve|Aruba)\s+(?:\w+)\s+(?:ProCurve\s+)?Switch\s+(?P<platform>\S+),"
        r"\s+revision\s+(?P<version>\S+),\s+ROM\s+(?P<bootprom>\S+)",
        re.MULTILINE,
    )
    rx_ver_new = re.compile(
        r"^(?:HP|ProCurve|Aruba)\s+(?:\S+\s+)?(?P<platform>\S+)\s+Switch(?: Stack)?,"
        r"\s+revision\s+(?P<version>\S+),\s+ROM\s+(?P<bootprom>\S+)",
        re.MULTILINE,
    )
    rx_aruba_instant_on = re.compile(
        r"^(?:Aruba Instant On)\s+(?P<platform>.+)\s+Switch(?: Stack)?\s+(\S+),"
        r"\s+(?P<version>\S+).+,\s*(?P<bootprom>U-Boot.+)",
        re.MULTILINE,
    )

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        if v.startswith("Aruba Instant On"):
            match = self.rx_aruba_instant_on.search(v)
        else:
            match = self.rx_ver.search(v)
        if not match:
            match = self.ensure_search(self.rx_ver_new, v)
        return {
            "vendor": "HP",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {"Boot PROM": match.group("bootprom")},
        }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        try:
            v = self.cli("walkMIB sysDescr", cached=True).replace("sysDescr.0 = ", "")
        except self.CLISyntaxError as e:
            raise NotImplementedError from e
        match = self.rx_ver.search(v)
        if not match:
            match = self.ensure_search(self.rx_ver_new, v)
        return {
            "vendor": "HP",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {"Boot PROM": match.group("bootprom")},
        }
