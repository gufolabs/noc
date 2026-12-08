# ---------------------------------------------------------------------
# Harmonic.ProStream1000.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from xml.dom.minidom import parseString

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HarmonicProStream1000Profile


class Script(BaseGetConfig[HarmonicProStream1000Profile]):
    name = "Harmonic.ProStream1000.get_config"

    DATA = '<AFRICA><Platform ID="1" Action="GET_TREE" /></AFRICA>'
    rx_sub = re.compile("\n\t+\n+", re.MULTILINE | re.DOTALL)

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.http.get("/BrowseConfig", data=self.DATA, use_basic=True)
        config = self.strip_first_lines(config, 1)
        config = parseString(config)
        config = config.toprettyxml()
        config = self.rx_sub.sub("\n", config)
        return config.replace(">\n</", "></")
