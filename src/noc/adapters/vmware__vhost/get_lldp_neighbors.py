# ---------------------------------------------------------------------
# VMWare.vHost.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_lldp_neighbors import IGetLLDPNeighbors

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vHost.get_lldp_neighbors"
    interface = IGetLLDPNeighbors

    def execute_controller(self, hid, **kwargs):
        h = self.vim.get_host_by_id(hid)
        assert self.controller is not None
        hns = h.configManager.networkSystem
        result = []
        for q in hns.QueryNetworkHint():
            if q.lldpInfo is None:
                continue
            nei = {"remote_port": q.lldpInfo.portId, "remote_chassis_id": q.lldpInfo.chassisId}
            for param in q.lldpInfo.parameter:
                if param.key == "System Name":
                    nei["remote_system_name"] = param.value.strip()
            result.append({"local_interface": q.device, "neighbors": [nei]})
        return result

    def execute(self, **kwargs):
        assert self.controller is not None
        return self.execute_controller(hid=self.controller.global_id)
