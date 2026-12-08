# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import ZTEZXDSL531Profile


class Script(BaseGetConfig[ZTEZXDSL531Profile]):
    name = "ZTE.ZXDSL531.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        if self.access_profile.scheme == self.TELNET:
            config = self.cli("dumpcfg")
        elif self.access_profile.scheme == self.HTTP:
            config = self.http.post("/psiBackupInfo.cgi")
        else:
            msg = "Unsupported access scheme"
            raise Exception(msg)
        return self.cleaned_config(config)
