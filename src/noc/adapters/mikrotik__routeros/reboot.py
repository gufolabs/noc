# ---------------------------------------------------------------------
# MikroTik.RouterOS.reboot
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.reboot import IReboot
from noc.core.script.base import BaseScript


class Script(BaseScript):
    name = "MikroTik.RouterOS.reboot"
    interface = IReboot

    def execute(self, **kwargs: Any) -> None:
        self.cli("/system reboot", nowait=True)
