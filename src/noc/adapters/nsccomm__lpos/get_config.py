# ---------------------------------------------------------------------
# NSCComm.LPOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import NSCCommLPOSProfile


class Script(BaseGetConfig[NSCCommLPOSProfile]):
    name = "NSCComm.LPOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        if self.is_sprinter:
            return ""
        v = self.cli("show cfg.sys")
        return self.cleaned_config(v)
