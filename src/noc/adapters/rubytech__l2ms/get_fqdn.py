# ---------------------------------------------------------------------
# Rubytech.l2ms.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import Rubytechl2msProfile


class Script(BaseGetFQDN[Rubytechl2msProfile]):
    name = "Rubytech.l2ms.get_fqdn"
    always_prefer = "S"

    rx_hostname = re.compile(r"Device Name\s+:\s(?P<hostname>\S+)\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        self.cli("system")
        v = self.cli("show")

        match = self.rx_hostname.search(v)
        if match:
            return match.group("hostname")
        raise NotImplementedError
