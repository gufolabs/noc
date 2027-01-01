# ---------------------------------------------------------------------
# Eltex.MES.get_copper_tdr_diag
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_copper_tdr_diag import BaseGetCopperTDRDiag, GetCopperTDRDiagItem

from .profile import EltexMESProfile


class Script(BaseGetCopperTDRDiag[EltexMESProfile]):
    name = "Eltex.MES.get_copper_tdr_diag"
    rx_diag = re.compile(
        r"Cable on port\s+(?P<interface>\S+)\s+(?P<status>(is open|has short circuit))\s+at\s+(?P<length>\d+)\s+m",
        re.IGNORECASE,
    )
    rx_diag_good = re.compile(
        r"Cable on port\s+(?P<interface>\S+)\s+(?P<status>is good)", re.IGNORECASE
    )
    variance = 100

    def parce_pair(self, pair, status, distance=None) -> dict[str, Any]:
        pair = int(pair)
        if status == "is good":
            st = "T"
        elif status == "is open":
            st = "O"
        elif status == "has short circuit":
            st = "S"
        elif status == "Not Support":
            st = "N"
        else:
            raise self.NotSupportedError
        if distance is not None:
            return {
                "pair": pair,
                "status": st,
                "distance_cm": int(distance),
                "variance_cm": self.variance,
            }
        return {"pair": pair, "status": st, "distance_cm": 0}

    def execute(self, interface=None, **kwargs: Any) -> list[GetCopperTDRDiagItem]:
        r = []
        if interface is None:
            interface_status = {}
            diag = ""
            for s in self.scripts.get_interface_status():
                interface_status[s["interface"]] = s["status"]
                diag = diag + self.cli(f"test cable-diagnostics tdr interface {s['interface']}")
        else:
            diag = self.cli(f"test cable-diagnostics tdr interface {interface}")

        for l in diag.split("\n"):
            match = self.rx_diag.search(l)
            if match:
                status = match.group("status")
                length = int(match.group("length")) * 100
                pairs = [self.parce_pair(i, status, length) for i in [1, 2, 3, 4]]
                r.append({"interface": match.group("interface"), "pairs": pairs})
            match = self.rx_diag_good.search(l)
            if match:
                status = match.group("status")
                length = 0
                pairs = []
                pairs.extend(self.parce_pair(i, status, length) for i in [1, 2, 3, 4])
                r.append({"interface": match.group("interface"), "pairs": pairs})
        return cast("list[GetCopperTDRDiagItem]", r)
