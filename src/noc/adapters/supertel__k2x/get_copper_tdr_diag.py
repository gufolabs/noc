# ---------------------------------------------------------------------
# Supertel.K2X.get_copper_tdr_diag
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_copper_tdr_diag import BaseGetCopperTDRDiag, GetCopperTDRDiagItem

from .profile import SupertelK2XProfile


class Script(BaseGetCopperTDRDiag[SupertelK2XProfile]):
    name = "Supertel.K2X.get_copper_tdr_diag"

    variance = 100

    rx_tdr = re.compile(
        r"\s*(?P<interface>g\d+)\s+"
        r"(?P<status>(OK|Open cable|Short cable|No cable))\s+"
        r"((?P<length>\d+)\s+\S+\s+\S+\s*|)$",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetCopperTDRDiagItem]:
        r = []
        if interface is None:
            for i in self.scripts.get_interface_status():
                self.cli(f"test copper-port tdr {i['interface']}")
            cmd = "show copper-ports tdr"
        else:
            self.cli(f"test copper-port tdr {interface}")
            cmd = f"show copper-ports tdr {interface}"

        status = {"OK": "T", "Open cable": "O", "Short cable": "S", "No cable": "N"}

        for match in self.rx_tdr.finditer(self.cli(cmd)):
            status_ = match.group("status")
            if match.group("length"):
                length = int(match.group("length")) * 100
            else:
                length = 0
            pairs = [
                {
                    "pair": pair,
                    "status": status[status_],
                    "distance_cm": int(length),
                    "variance_cm": self.variance,
                }
                for pair in [1, 2, 3, 4]
            ]
            r.append({"interface": match.group("interface"), "pairs": pairs})
        return cast("list[GetCopperTDRDiagItem]", r)
