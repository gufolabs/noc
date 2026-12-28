# ---------------------------------------------------------------------
# Harmonic.DiviComElectra.get_config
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

from .profile import HarmonicDiviComElectraProfile


class Script(BaseGetConfig[HarmonicDiviComElectraProfile]):
    name = "Harmonic.DiviComElectra.get_config"

    postfix = "cgi-bin/fullxml?addLicense=yes&addFilelist=yes&addImagelist=yes&addAlarmsCurrent=yes&addAlarmsHistory=yes&addErrors=yes&"
    rx_sub = re.compile("\n\t+\n+", re.DOTALL | re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetConfigItem] | str:
        data = self.http.get("/" + self.postfix)
        parsing = parseString(data)
        data = parsing.toprettyxml()
        return self.rx_sub.sub("\n", data)
