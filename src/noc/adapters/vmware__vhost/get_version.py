# ---------------------------------------------------------------------
# VMWare.vHost.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import IGetVersion

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vHost.get_version"
    cache = True
    interface = IGetVersion

    def execute_controller(self, hid: int | None) -> dict[str, Any]:
        h = self.vim.get_host_by_id(hid)
        assert self.controller is not None
        return {
            "vendor": "VMWare",
            "platform": str(h.summary.config.product.name),
            "version": h.summary.config.product.version,
        }

    def execute(self, **kwargs):
        assert self.controller is not None
        return self.execute_controller(hid=self.controller.global_id)
