# ---------------------------------------------------------------------
# DLink.DGS3100.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetConfig[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        return self.cleaned_config(self.cli("show configuration running"))
