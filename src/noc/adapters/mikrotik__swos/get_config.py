# ---------------------------------------------------------------------
# MikroTik.SwOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import MikroTikSwOSProfile


class Script(BaseGetConfig[MikroTikSwOSProfile]):
    name = "MikroTik.SwOS.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        return self.http.get("/backup.swb", cached=True, eof_mark=b"}")
        # config = self.profile.parseBrokenJson(config)
