# ---------------------------------------------------------------------
# Linksys.VoIP.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem
from noc.core.text import strip_html_tags

from .profile import LinksysVoIPProfile


class Script(BaseGetConfig[LinksysVoIPProfile]):
    name = "Linksys.VoIP.get_config"

    rx_line = re.compile(r"^(Current Time:|Broadcast Bytes|{|}|table|\.|function|var|onLoad|\s+|$)")

    def execute(self, **kwargs: Any) -> list[GetConfigItem] | str:
        conf = self.http.get("/")
        conf = strip_html_tags(conf)
        conf = self.cleaned_config(conf)
        conf = conf.split("\n")
        config = []
        for l in conf:
            match = self.rx_line.match(l)
            if not match:
                config.append(l)
        return "\n".join(config)
