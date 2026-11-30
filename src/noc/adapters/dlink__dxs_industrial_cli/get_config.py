# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# NOC modules
from noc.core.script.base import BaseScript
from noc.core.script.error import CLIOperationError
from noc.sa.interfaces.igetconfig import IGetConfig


class Script(BaseScript):
    name = "DLink.DxS_Industrial_CLI.get_config"
    interface = IGetConfig

    def execute_cli(self, policy="r"):
        assert policy in ("r", "s")
        if policy == "s":
            config = self.cli("show startup-config")
        else:
            config = self.cli("show running-config")
            if "System locked by other session" in config:
                msg = "System locked by other session!"
                raise CLIOperationError(msg)
        config = self.strip_first_lines(config, 3)
        return self.cleaned_config(config)
