# ---------------------------------------------------------------------
# Audiocodes.Mediant2000.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import AudiocodesMediant2000Profile


class Script(BaseGetConfig[AudiocodesMediant2000Profile]):
    name = "Audiocodes.Mediant2000.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        if "http_protocol" in self.credentials:
            return self.execute_http()
        return self.execute_cli()

    def execute_cli(self, **kwargs: Any) -> list[GetConfigItem] | str:
        self.cli("conf")
        config = self.cli("cf get")
        return self.cleaned_config(config)

    def execute_http(self) -> list[GetConfigItem] | str:
        config = self.http.get("/FS/BOARD.ini")
        return self.cleaned_config(config)
