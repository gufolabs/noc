# ---------------------------------------------------------------------
# Cisco.IOSXR.get_lacp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lacp_neighbors import BaseGetLACPNeighbors, GetLACPNeighbors

from .profile import CiscoIOSXRProfile


class Script(BaseGetLACPNeighbors[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_lacp_neighbors"
    pattern_split_1 = re.compile(r"^(\s+[-]+)+$")
    pattern_split_2 = re.compile(r"^\s+Link is.+")
    split_group_re = re.compile(r"\nBundle-\w+(\d+)")
    split_group2_re = re.compile(r"\nBundle-\D+(\d+)")
    split_group3_re = re.compile(r"\n?[-]{5,}")
    rx_partner_system = re.compile(r"Partner system:.+")
    rx_partner_port = re.compile(r"Partner port:.+")
    rx_actor_port = re.compile(r"Actor port:.+")

    rx_sys_id = re.compile(
        r"\s*(?P<sys_id>\w{2}-\w{2}-\w{2}-\w{2}-\w{2}-\w{2})",
        re.IGNORECASE | re.DOTALL,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        r = []
        v = self.cli("show lacp system-id")
        sys_id = self.ensure_search(self.rx_sys_id, v)
        sys_id = sys_id.group("sys_id")

        try:
            v = self.cli("show bundle")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        port = {}
        for block in self.split_group_re.split(v):
            table = False
            for l in block.splitlines():
                if not l:
                    continue
                if self.pattern_split_1.match(l) or self.pattern_split_2.match(l):
                    continue
                l_l = l.split()
                if table:
                    port[int(l_l[4], 0)] = l_l[0]
                if l_l[0] == "Port":
                    table = True

        try:
            v = self.cli("show lacp io")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for cn_block, block in enumerate(self.split_group2_re.split(v)[1:], start=1):
            if cn_block % 2:
                chan_num = block
                continue

            block = block.strip()
            bundle = []
            for sub_block in self.split_group3_re.split(block)[1:]:
                dc_bundle = {}
                sub_block = sub_block.strip()
                if not sub_block:
                    continue

                for l in sub_block.splitlines():
                    if self.rx_partner_system.match(l):
                        l_l = l.split()
                        dc_bundle["remote_system_id"] = l_l[3]
                    elif self.rx_partner_port.match(l):
                        l_l = l.split()
                        dc_bundle["remote_port_id"] = int(l_l[3], 16)
                    elif self.rx_actor_port.match(l):
                        l_l = l.split()
                        actor_port = int(l_l[3], 16)

                if actor_port in port:
                    dc_bundle["interface"] = port[actor_port]
                    dc_bundle["local_port_id"] = actor_port
                    bundle.append(dc_bundle)

            if bundle:
                r.append(
                    {
                        "lag_id": chan_num,
                        "interface": "Bundle-Ether" + chan_num,
                        "system_id": sys_id,
                        "bundle": bundle,
                    }
                )
        return cast("list[GetLACPNeighbors]", r)
