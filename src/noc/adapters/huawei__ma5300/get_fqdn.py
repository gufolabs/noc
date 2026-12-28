# ---------------------------------------------------------------------
# Huawei.MA5300.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import HuaweiMA5300Profile


class Script(BaseGetFQDN[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_fqdn"

    always_prefer = "S"

    rx_hostname = re.compile(r"hostname\s+(?P<hostname>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.cli("show all-config | include hostname")
        match = self.ensure_search(self.rx_hostname, v)
        if match:
            return match.group("hostname")
