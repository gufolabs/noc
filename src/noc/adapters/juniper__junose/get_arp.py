# ---------------------------------------------------------------------
# Juniper.JUNOSe.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import JuniperJUNOSeProfile


class Script(BaseGetARP[JuniperJUNOSeProfile]):
    name = "Juniper.JUNOSe.get_arp"

    rx_line = re.compile(
        r"^\s*(?P<ip>\d+\.\d+\.\d+\.\d+)\s+\d+\s+"
        r"(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+"
        r"(?P<interface>\S+)"
    )

    def execute(self) -> list[GetARPItem]:
        return self.cli("show arp", list_re=self.rx_line)
