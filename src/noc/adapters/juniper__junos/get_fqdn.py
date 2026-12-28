# ---------------------------------------------------------------------
# Juniper.JUNOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import JuniperJUNOSProfile


class Script(BaseGetFQDN[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_fqdn"

    rx_config = re.compile(
        r"^host-name (?P<hostname>\S+);\s*\n(?:^domain-name (?P<dname>\S+);)?", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.cli("show configuration system | match -name", cached=True)
        match = self.rx_config.search(v)
        if match:
            fqdn = match.group("hostname")
            if match.group("dname"):
                fqdn = f"{fqdn}.{match.group('dname')}"
            return fqdn
        raise NotImplementedError
