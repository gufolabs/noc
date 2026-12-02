# ---------------------------------------------------------------------
# Raritan.DominionSX.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import os
from urllib.parse import urlparse

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import RaritanDominionSXProfile


class Script(BaseGetConfig[RaritanDominionSXProfile]):
    name = "Raritan.DominionSX.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        self.cli("maintenance")
        with self.servers.ftp() as ftp:
            p = urlparse(ftp.get_url(self.access_profile.address))
            path, file = os.path.split(p.path)
            self.cli(
                f"backup ip {p.netloc} login anonymous password anonymous path {path} file {file}"
            )
            config = ftp.get_data()
        self.cli("top")
        return self.cleaned_config(config)
