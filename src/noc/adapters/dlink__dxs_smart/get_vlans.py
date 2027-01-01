# ---------------------------------------------------------------------
# DLink.DxS_Smart.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import DLinkDxSSmartProfile


class Script(BaseGetVlans[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.get_vlans"
    always_prefer = "S"

    def execute_snmp(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        pmib = self.profile.get_pmib(self.scripts.get_version())
        if pmib is None:
            raise NotImplementedError
        # DXS-1210-10TS has different OID for vlans
        f_oid = pmib + ".7.6.1.1"
        if pmib == "1.3.6.1.4.1.171.10.139.2.1":
            f_oid = pmib + ".4.2.2.1.1"
        r.extend(
            {"vlan_id": oid.split(".")[-1], "name": v}
            for oid, v in self.snmp.getnext(f_oid, bulk=True)
        )
        return cast("list[GetVlansItem]", r)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        vlans = self.profile.get_vlans(self)
        r.extend({"vlan_id": v["vlan_id"], "name": v["vlan_name"]} for v in vlans)
        return cast("list[GetVlansItem]", r)
