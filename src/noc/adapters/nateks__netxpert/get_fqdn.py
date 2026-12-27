# ---------------------------------------------------------------------
# Nateks.netxpert.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import NateksNetXpertProfile


class Script(BaseGetFQDN[NateksNetXpertProfile]):
    name = "Nateks.NetXpert.get_fqdn"
    always_prefer = "S"

    rx_hostname = re.compile(r"(?P<hostname>\S+) uptime is", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.cli("show version")
        match = self.rx_hostname.search(v)
        if match:
            return match.group("hostname")
        raise NotImplementedError
