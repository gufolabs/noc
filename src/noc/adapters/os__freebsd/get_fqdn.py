# ---------------------------------------------------------------------
# OS.FreeBSD.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import OSFreeBSDProfile


class Script(BaseGetFQDN[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_fqdn"
    rx_hostname = re.compile(r"^(?P<hostname>\S+)")

    def execute(self, **kwargs: Any) -> str:
        match = self.ensure_search(self.rx_hostname, self.cli("hostname"))
        return match.group("hostname")
