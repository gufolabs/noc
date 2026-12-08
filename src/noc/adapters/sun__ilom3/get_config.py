# ---------------------------------------------------------------------
# Sun.iLOM3.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import SuniLOM3Profile


class Script(BaseGetConfig[SuniLOM3Profile]):
    name = "Sun.iLOM3.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        self.cli("cd /SP/config")
        with self.servers.ftp() as ftp:
            url = ftp.get_url(self.access_profile.address)
            self.cli(f"dump -destination {url}")
            config = ftp.get_data()
        self.cli("cd /")
        return self.cleaned_config(config)
