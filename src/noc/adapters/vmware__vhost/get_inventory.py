# ---------------------------------------------------------------------
# VMWare.vHost.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_inventory import IGetInventory

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vHost.get_inventory"
    interface = IGetInventory

    def execute_controller(self, hid: int | None):
        h = self.vim.get_host_by_id(hid)
        assert self.controller is not None
        serial = h.hardware.systemInfo.serialNumber
        if not serial:
            for info in h.hardware.systemInfo.otherIdentifyingInfo:
                if info.identifierValue:
                    serial = info.identifierValue
                    break
        return [
            {
                "type": "CHASSIS",
                "vendor": h.hardware.systemInfo.vendor,
                "part_no": h.hardware.systemInfo.model,
                "serial": serial,
                "revision": h.hardware.biosInfo.biosVersion,
            }
        ]

    def execute(self, **kwargs):
        assert self.controller is not None
        return self.execute_controller(hid=self.controller.global_id)
