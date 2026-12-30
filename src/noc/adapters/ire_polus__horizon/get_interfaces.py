# ----------------------------------------------------------------------
# IRE-Polus.Horizon..get_interfaces
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import Component, IREPolusHorizonProfile


class Script(BaseGetInterfaces[IREPolusHorizonProfile]):
    name = "IRE-Polus.Horizon.get_interfaces"

    def execute(self, **kwargs) -> list[GetInterfaces]:
        r = {}
        crate, cu_slot = self.profile.get_cu_slot(self)
        cu_params = self.http.get(
            f"/api/devices/params?crateId={crate}&slotNumber={cu_slot}&fields=name,value,description",
            json=True,
            cached=True,
        )
        components = Component.from_params(cu_params["params"])
        for c_name in components:
            if not c_name.startswith("Port"):
                continue
            if c_name not in r:
                r[c_name] = {
                    "type": "physical",
                    "name": c_name,
                    "admin_status": False,
                    "oper_status": False,
                    "hints": ["noc::interface::role::uplink"],
                    "subinterfaces": [],
                }
            # if p.name == "Mode":
            #     r[p.component]["oper_status"] = p.value != "Unknown"
            # if p.name == "SetState":
            #    r[p.component]["admin_status"] = p.value == "IS"

        return cast("list[GetInterfaces]", [{"interfaces": list(r.values())}])
