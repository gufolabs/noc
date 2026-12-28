# ---------------------------------------------------------------------
# Qtech.QSW2800.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN
from noc.core.comp import smart_text

from .profile import QtechQSW2800Profile


class Script(BaseGetFQDN[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_fqdn"
    always_prefer = "S"

    rx_hostname = re.compile(r"^hostname (?P<hostname>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        # Getting pattern prompt
        v = self.get_cli_stream()
        pattern = smart_text(v.patterns["prompt"].pattern)
        return pattern.split("(?")[0][1:].replace("\\", "")
