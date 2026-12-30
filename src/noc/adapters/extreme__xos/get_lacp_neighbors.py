# ---------------------------------------------------------------------
# Extreme.XOS.get_lacp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lacp_neighbors import BaseGetLACPNeighbors, GetLACPNeighbors

from .profile import ExtremeXOSProfile


class Script(BaseGetLACPNeighbors[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_lacp_neighbors"
    split_re = re.compile(r"(\S+)'s state information is:", re.IGNORECASE)
    system_id = re.compile(r"System MAC\s*:\s*(?P<system_id>\S+)")

    @staticmethod
    def get_local_id(port_name):
        # Local id for stack: 1:49 -> 1049, for non-stack ?
        if ":" in port_name:
            return int("{}0{}".format(*tuple(port_name.split(":"))))
        return int(port_name)

    def execute(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        r = []
        bundle = []

        try:
            v = self.cli("show lacp")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        system_mac = self.ensure_search(self.system_id, v).group(1)
        lags_table = self.profile.parse_table_struct(
            v, header_start="Lag", table_start="-------", table_end="======="
        )

        i = 1  # LAG ID, where you...
        for lag in lags_table:
            if not lag["Lag "]:
                continue
            v = self.cli(f"show lacp lag {lag['Lag '][0]}")
            info = self.profile.parse_table_struct(
                v.split("Port list:")[0],
                header_start="Lag",
                table_start="-------",
                table_end="=======",
            )
            bundle.extend(
                {
                    "interface": b["Member Port"][0],
                    "local_port_id": self.get_local_id(b["Member Port"][0]),
                    "remote_system_id": info[0]["Partner MAC"][0],
                    "remote_port_id": int(b["Partner Port"][0]),
                }
                for b in self.profile.parse_table_struct(
                    v.split("Port list:")[1],
                    header_start="Member",
                    table_start="-------",
                    table_end="=======",
                )
            )

            r.append(
                {
                    "lag_id": i,
                    "interface": lag["Lag "][0],
                    "system_id": system_mac,
                    "bundle": bundle,
                }
            )
            i += 1

        return cast("list[GetLACPNeighbors]", r)
