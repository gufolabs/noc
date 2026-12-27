# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.sync_vlans import BaseSyncVlans, SyncVlans

from .profile import GenericHostProfile


class Script(BaseSyncVlans[GenericHostProfile]):
    name = "Generic.Host.sync_vlans"
    requires = ["get_vlans", "add_vlan", "remove_vlan"]

    def execute(self, vlans, tagged_ports=None, **kwargs: Any) -> SyncVlans:
        v_map = {}
        for v in vlans:
            v_map[v["vlan_id"]] = v["name"]
        r_vlans = self.scripts.get_vlans()
        dev_vlans = {v["vlan_id"] for v in r_vlans}
        db_vlans = {v["vlan_id"] for v in vlans}
        # Do not provision VLAN1
        dev_vlans.discard(1)
        db_vlans.discard(1)
        to_create = db_vlans - dev_vlans
        for vlan in to_create:
            self.scripts.add_vlan(vlan_id=vlan, name=v_map[vlan], tagged_ports=tagged_ports)
        to_remove = dev_vlans - db_vlans
        for vlan in to_remove:
            self.scripts.remove_vlan(vlan_id=vlan)

        return {"created": list(to_create), "removed": list(to_remove)}
