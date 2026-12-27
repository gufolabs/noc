# ---------------------------------------------------------------------
# VMWare.vHost.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC Modules
# NOC modules
from noc.core.adapters.get_fqdn import IGetFQDN

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vHost.get_fqdn"
    cache = True
    interface = IGetFQDN

    def execute_controller(self, hid: int | None):
        h = self.vim.get_host_by_id(hid)
        assert self.controller is not None
        return h.summary.config.name

    def execute(self, **kwargs):
        assert self.controller is not None
        return self.execute_controller(hid=self.controller.global_id)
