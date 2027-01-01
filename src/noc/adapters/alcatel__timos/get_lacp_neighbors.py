# ----------------------------------------------------------------------
# Alcatel.TIMOS.get_lacp_neighbors
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lacp_neighbors import BaseGetLACPNeighbors, GetLACPNeighbors

from .profile import AlcatelTIMOSProfile


class Script(BaseGetLACPNeighbors[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_lacp_neighbors"
    split_re = re.compile(r"(\S+)'s state information is:", re.IGNORECASE)
    sys_id = re.compile(r"System\sId\s*:\s*(?P<system_id>\S+)\s")

    def execute(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        r = []
        for lag in self.scripts.get_portchannel():
            try:
                v = self.cli(f"show {lag['interface'].replace('-', ' ')} lacp-partner")
            except self.CLISyntaxError as e:
                raise self.NotSupportedError from e

            try:
                v_s = self.sys_id.findall(self.cli("show lag detail"))[0]
            except self.CLISyntaxError as e:
                raise self.NotSupportedError from e

            m = {}
            is_table = False
            is_table_body = False
            bundle = []
            for l in v.splitlines():
                if ":" in l:
                    m[l.split(":", 1)[0].strip()] = l.split(":", 1)[1]
                if "Ports Partner operational information" in l:
                    is_table = True
                    continue
                if is_table and "------------" in l:
                    is_table_body = True
                    continue
                if is_table_body and "========" in l:
                    is_table = False
                    is_table_body = False
                if is_table_body:
                    row = l.split()
                    bundle.append(
                        {
                            "interface": row[0],
                            "local_port_id": row[1],
                            "remote_system_id": m["Partner system ID"].strip(),
                            "remote_port_id": row[2],
                        }
                    )
            r.append(
                {
                    "lag_id": lag["interface"].split("-")[1],
                    "interface": lag["interface"],
                    "system_id": v_s,
                    "bundle": bundle,
                }
            )
        return cast("list[GetLACPNeighbors]", r)
