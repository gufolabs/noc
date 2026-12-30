# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetVlans[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_vlans"

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        try:
            v = self.cli_detail(
                "/interface ethernet switch vlan print detail without-paging", cached=True
            )
            r = [{"vlan_id": d["vlan-id"]} for n, f, d in v if not f]
        except self.CLISyntaxError:
            r = []
        with suppress(self.CLISyntaxError):
            v = self.cli_detail("/interface bridge vlan print detail without-paging", cached=True)
            for n, f, d in v:
                if "X" in f or "D" in f:
                    continue
                vlans = self.expand_rangelist(d["vlan-ids"])
                for vlan in vlans:
                    for i in r:
                        if i["vlan_id"] == vlan:
                            break
                    else:
                        r.append({"vlan_id": vlan})
        return cast("list[GetVlansItem]", r)
