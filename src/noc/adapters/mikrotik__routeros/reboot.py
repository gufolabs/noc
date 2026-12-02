# ---------------------------------------------------------------------
# MikroTik.RouterOS.reboot
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.ireboot import IReboot
from noc.core.script.base import BaseScript


class Script(BaseScript):
    name = "MikroTik.RouterOS.reboot"
    interface = IReboot

    def execute(self):
        self.cli("/system reboot", nowait=True)
