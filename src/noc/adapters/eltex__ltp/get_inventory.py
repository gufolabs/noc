# ---------------------------------------------------------------------
# Eltex.LTP.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import EltexLTPProfile


class Script(BaseGetInventory[EltexLTPProfile]):
    name = "Eltex.LTP.get_inventory"
    cache = True

    rx_platform = re.compile(
        r"^\s*TYPE:\s+(?P<part_no>\S+)\s*\n"
        r"^\s*HW_revision:\s+(?P<revision>\S+)\s*\n"
        r"^\s*SN:\s+(?P<serial>\S+)",
        re.MULTILINE,
    )
    rx_pwr = re.compile(r"^\s*Module (?P<num>\d+): (?P<part_no>PM\S+)", re.MULTILINE)

    rx_version = re.compile(
        r"^Eltex (?P<platform>\S+) software version (?P<version>\S+\s+build\s+\d+)\s*"
    )

    def execute_snmp(self, **kwargs) -> list[GetInventory]:
        v = self.scripts.get_version()
        r = [{"type": "CHASSIS", "vendor": "ELTEX", "part_no": v["platform"]}]
        serial = self.capabilities.get("Chassis | Serial Number")
        if serial:
            r[-1]["serial"] = serial
        revision = self.capabilities.get("Chassis | HW Version")
        if revision:
            r[-1]["revision"] = revision
        pwr_num = self.snmp.get("1.3.6.1.4.1.35265.1.22.1.17.1.2.1")
        pwr_pn = self.snmp.get("1.3.6.1.4.1.35265.1.22.1.17.1.3.1")
        pwr_pn = pwr_pn.split()[0]
        r.append({"type": "PWR", "vendor": "ELTEX", "part_no": pwr_pn, "number": pwr_num})
        return cast("list[GetInventory]", r)

    def execute_cli(self, **kwargs) -> list[GetInventory]:
        try:
            v = self.cli("show system environment", cached=True)
        except self.CLISyntaxError as e:
            raise NotImplementedError from e
        match = self.ensure_search(self.rx_platform, v)
        platform = match.group("part_no")
        serial = match.group("serial")
        rev = match.group("revision")
        ver = self.cli("show version", cached=True)
        match = self.rx_version.search(ver)
        if platform and match:
            platform = match.group("platform")
        r = [
            {
                "type": "CHASSIS",
                "vendor": "ELTEX",
                "part_no": platform,
                "serial": serial,
                "revision": rev,
            }
        ]

        r.extend(
            {
                "type": "PWR",
                "vendor": "ELTEX",
                "part_no": match.group("part_no"),
                "number": match.group("num"),
            }
            for match in self.rx_pwr.finditer(v)
        )
        return cast("list[GetInventory]", r)
