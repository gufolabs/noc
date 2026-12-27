# ---------------------------------------------------------------------
# VMWare.vHost.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC Modules
# NOC modules
from noc.core.adapters.get_chassis_id import IGetChassisID

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vHost.get_chassis_id"
    cache = True
    interface = IGetChassisID

    def execute_controller(self, hid: int | None):
        h = self.vim.get_host_by_id(hid)
        assert self.controller is not None
        r = []
        for v_nic in h.config.network.vnic:
            if not v_nic.spec.mac:
                continue
            r.append({"first_chassis_mac": v_nic.spec.mac, "last_chassis_mac": v_nic.spec.mac})
        return r

    def execute(self, **kwargs):
        assert self.controller is not None
        return self.execute_controller(hid=self.controller.global_id)
