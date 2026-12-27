# ---------------------------------------------------------------------
# Sencore.Probe.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import SencoreProbeProfile


class Script(BaseGetConfig[SencoreProbeProfile]):
    name = "Sencore.Probe.get_config"

    suffixes = ["/probe/status", "/probe/generaldata?&&", "/probe/etrdata?&&"]

    def execute(self, **kwargs: Any) -> list[GetConfigItem] | str:
        result = ['<?xml version="1.0"?>\n<Root>']

        for suffix in self.suffixes:
            data = self.http.get(suffix)
            data = data.replace('<?xml version="1.0"?>', "")
            result.append(data)
        result.append("</Root>")
        config = "\n".join(result)

        return self.cleaned_config(config)
