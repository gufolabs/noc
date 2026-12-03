# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import BrocadeCERADVProfile


class Script(BaseGetConfig[BrocadeCERADVProfile]):
    """
    Brocade.CER-ADV.get_config
    """

    name = "Brocade.CER-ADV.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show config")
        config = self.strip_first_lines(config, 2)
        return self.cleaned_config(config)
