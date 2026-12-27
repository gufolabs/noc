# ---------------------------------------------------------------------
# Alstec.24xx.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN
from noc.core.comp import smart_text

from .profile import Alstec24xxProfile


class Script(BaseGetFQDN[Alstec24xxProfile]):
    name = "Alstec.24xx.get_fqdn"

    def execute_cli(self, **kwargs: Any) -> str:
        # Getting pattern prompt
        self.cli("")
        v = self.get_cli_stream()
        pattern = smart_text(v.patterns["prompt"].pattern)
        return pattern.split(r"\(", 1)[1].split("\\)", 1)[0].replace("\\", "")
