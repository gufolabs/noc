# ---------------------------------------------------------------------
# InfiNet.WANFlexX.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import InfiNetWANFlexXProfile


class Script(BaseGetFQDN[InfiNetWANFlexXProfile]):
    name = "InfiNet.WANFlexX.get_fqdn"
    always_prefer = "S"

    rx_hostname = re.compile(r"SysName:      \| (?P<hostname>\S+)", re.MULTILINE)

    def execute_cli(self) -> str:
        v = self.cli("lldp local")
        match = self.rx_hostname.search(v)
        if match:
            return match.group("hostname")
        raise NotImplementedError
