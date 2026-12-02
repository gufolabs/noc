# ---------------------------------------------------------------------
# Beward.BD.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import BewardBDProfile


class Script(BaseGetConfig[BewardBDProfile]):
    name = "Beward.BD.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.http.get(
            "/cgi-bin/admin/param.cgi?action=list", json=False, cached=True, use_basic=True
        )
        users = self.http.get(
            "/cgi-bin/admin/privacy.cgi?", json=False, cached=True, use_basic=True
        )
        return config + "\n".join("user=" + u for u in users.splitlines() if u.strip())
