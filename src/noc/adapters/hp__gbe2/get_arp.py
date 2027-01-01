# ---------------------------------------------------------------------
# HP.GbE2.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HPGbE2Profile

rx_line = re.compile(
    r"^\s*(?P<ip>\d+\.\d+\.\d+\.\d+).+?(?P<mac>[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2})\s+\d+\s+(?P<interface>\S+)"
)


class Script(BaseGetARP[HPGbE2Profile]):
    name = "HP.GbE2.get_arp"

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = cast("list[GetARPItem]", self.cli("/i/l3/arp/dump", list_re=rx_line))
        self.cli("/")
        return r
