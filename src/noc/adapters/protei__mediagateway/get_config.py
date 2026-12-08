# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import ProteiMediaGatewayProfile


class Script(BaseGetConfig[ProteiMediaGatewayProfile]):
    name = "Protei.MediaGateway.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        self.cli("cd /usr/protei/CLI/Client")
        self.cli("./clip")
        for i in range(5):
            r = self.cli("end")
            if "parent." in r:
                break
        self.cli("show-recursive")
        config = self.cli("")
        return self.cleaned_config(config)
