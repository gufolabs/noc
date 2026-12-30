# ---------------------------------------------------------------------
# VMWare.vMachine.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import IGetVersion
from noc.core.error import ERR_CLI_AUTH_FAILED, NOCError

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vMachine.get_version"
    cache = True
    interface = IGetVersion

    def execute_controller(self, hid: int | None) -> dict[str, Any]:
        vm = self.vim.get_vm_by_id(hid)
        return {
            "vendor": "VMWare",
            "platform": str(vm.config.guestId),
            "version": vm.config.guestFullName,
        }

    def execute(self, **kwargs):
        if not self.controller:
            raise NOCError(code=ERR_CLI_AUTH_FAILED, msg="Not set Controller")
        return self.execute_controller(hid=self.controller.global_id)
