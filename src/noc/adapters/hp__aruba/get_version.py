# ---------------------------------------------------------------------
# HP.Aruba.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib
from noc.core.text import parse_kv

from .profile import HPArubaProfile


class Script(BaseGetVersion[HPArubaProfile]):
    name = "HP.Aruba.get_version"
    cache = True

    parse_kv_map = {
        "vendor": "vendor",
        "product name": "product_name",
        "arubaos-cx version": "version",
        "chassis serial nbr": "serial",
    }

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show system", cached=True)
        v = parse_kv(self.parse_kv_map, v)
        r = {
            "vendor": "Aruba",
            "platform": v["product_name"],
            "version": v["version"],
            "attributes": {},
        }
        if "serial" in v:
            r["attributes"]["Serial Number"] = v["serial"]
        return cast("GetVersion", r)

    def execute_snmp(self, **kwargs) -> GetVersion:
        v = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        v = v.split()
        r = {
            "vendor": "Aruba",
            "platform": " ".join(v[1:-1]),
            "version": v[-1],
            "attributes": {},
        }
        serial = self.snmp.get(mib["ENTITY-MIB::entPhysicalSerialNum", 1])
        if v:
            r["attributes"]["Serial Number"] = serial
        hw = self.snmp.get(mib["ENTITY-MIB::entPhysicalHardwareRev", 1])
        if hw:
            r["attributes"]["HW version"] = hw
        return cast("GetVersion", r)
