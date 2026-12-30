# ---------------------------------------------------------------------
# Huawei.VRP.get_ndp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_huawei_ndp_neighbors import (
    BaseGetHuaweiNDPNeighbors,
    GetHuaweiNDPNeighbors,
)

from .profile import HuaweiVRPProfile


class Script(BaseGetHuaweiNDPNeighbors[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_huawei_ndp_neighbors"

    neigh_split = re.compile(r"^\sInterface:\s", re.IGNORECASE | re.MULTILINE)

    neigh = re.compile(
        r"^\s*(?P<local_interface>\S+).+?"
        r"^\s*MAC\sAddress\s*:\s(?P<chassis_mac>\S+).+?"
        r"^\s*Port\sName\s*:\s(?P<interface>\S+).+?"
        r"^\s*Device\sName\s*:\s(?P<name>\S+).+?",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(self, **kwargs) -> list[GetHuaweiNDPNeighbors]:
        data = []
        column = ("chassis_mac", "interface", "name")
        v = self.cli("display ndp")

        neighbors = self.neigh_split.split(v)
        for b in neighbors:
            match = self.neigh.match(b)
            if match:
                n = match.groups()
                data.append({"local_interface": n[0], "neighbors": [dict(zip(column, n[1:]))]})
        return cast("list[GetHuaweiNDPNeighbors]", data)
