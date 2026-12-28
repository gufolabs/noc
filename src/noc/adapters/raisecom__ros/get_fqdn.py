# ---------------------------------------------------------------------
# Raisecom.ROS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import RaisecomROSProfile


class Script(BaseGetFQDN[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_fqdn"

    rx_hostname = re.compile(r"^hostname (?P<hostname>\S+)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        fqdn = ""
        # v = self.cli("show lldp local system-data")
        v = self.cli("show running-config | i hostname")
        match = self.rx_hostname.search(v)
        if match:
            fqdn = match.group("hostname")
        return fqdn
