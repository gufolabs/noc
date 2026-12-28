# ---------------------------------------------------------------------
# Tangram.GT21.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
import re
from typing import Any
from xml.dom.minidom import parseString

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import TangramGT21Profile


class Script(BaseGetConfig[TangramGT21Profile]):
    name = "Tangram.GT21.get_config"

    rx_html = re.compile(r"""<html>.+</html>""", re.VERBOSE | re.MULTILINE | re.DOTALL)
    rx_xml = re.compile(
        r"""<?xml.+><settings.+></settings>""", re.VERBOSE | re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> list[GetConfigItem] | str:
        config = self.http.get("/um/backup.binc")
        match_xml = self.rx_xml.search(config)
        if match_xml:
            if config.find("&lt;") != -1:
                config = config.replace("&lt;", "<")
            if config.find("&gt;") != -1:
                config = config.replace("&gt;", ">")
            parsing = parseString(config)
            return parsing.toprettyxml()

        return self.cleaned_config(config)
