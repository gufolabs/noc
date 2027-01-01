# ---------------------------------------------------------------------
# HP.1910.get_copper_tdr_diag
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_copper_tdr_diag import BaseGetCopperTDRDiag, GetCopperTDRDiagItem

from .profile import HP1910Profile


class Script(BaseGetCopperTDRDiag[HP1910Profile]):
    name = "HP.1910.get_copper_tdr_diag"
    TIMEOUT = 600

    rx_diag = re.compile(r"^Cable status: (?P<status>\S+), (?P<length>\d+) metres")
    variance = 100

    def parce_pair(self, pair, status, distance=None):
        pair = int(pair)
        if status == "normal":
            st = "T"
        elif status == "abnormal(open)":
            st = "O"
        elif status == "abnormal(short)":
            st = "S"
        elif status == "abnormal(unknown)":
            st = "N"
        else:
            raise self.NotSupportedError
        if distance is None:
            msg = f"No distance for pair {pair}"
            raise self.NotSupportedError(msg)
        return {
            "pair": pair,
            "status": st,
            "distance_cm": int(distance),
            "variance_cm": self.variance,
        }

    def execute(self, interface=None, **kwargs: Any) -> list[GetCopperTDRDiagItem]:
        r = []
        with self.configure():
            if interface is None:
                diag = ""
                for iface in self.scripts.get_interface_status():
                    diag = self.cli(
                        f"interface {iface['interface'].replace('Ge ', 'GigabitEthernet ')}"
                    )
                    diag = self.cli("virtual-cable-test")
                    match = self.rx_diag.search(diag)
                    if match:
                        status = match.group("status")
                        length = int(match.group("length")) * 100
                        pairs = [self.parce_pair(i, status, length) for i in [1, 2, 3, 4]]
                        r.append({"interface": iface["interface"], "pairs": pairs})
            else:
                diag = self.cli(f"interface {interface.replace('Ge ', 'GigabitEthernet ')}")
                diag = self.cli("virtual-cable-test")
                match = self.rx_diag.search(diag)
                if match:
                    status = match.group("status")
                    length = int(match.group("length")) * 100
                    pairs = []
                    pairs.extend(self.parce_pair(i, status, length) for i in [1, 2, 3, 4])
                    r.append({"interface": interface, "pairs": pairs})
        return cast("list[GetCopperTDRDiagItem]", r)
