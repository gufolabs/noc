# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem
from noc.core.script.error import CLIOperationError

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetConfig[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_config"

    def execute_cli(self, policy="r", **kwargs: Any) -> list[GetConfigItem] | str:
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
