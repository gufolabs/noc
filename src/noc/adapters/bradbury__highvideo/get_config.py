# ---------------------------------------------------------------------
# Bradbury.HighVideo.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
import orjson

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig

from .profile import BradburyHighVideoProfile


class Script(BaseGetConfig[BradburyHighVideoProfile]):
    name = "Bradbury.HighVideo.get_config"
    TIMEOUT = 240
    CLI_TIMEOUT = 240
    SECTIONS = ["load-Servers", "load-Channels", "load-Profiles", "load-Multiplexes"]

    def execute(self, **kwargs) -> str:
        result = {}
        for section in self.SECTIONS:
            result[section] = self.http.post("/upload/", data=section, json=True, use_basic=True)
        return orjson.dumps(result, option=orjson.OPT_INDENT_2).decode()
