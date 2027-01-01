# ---------------------------------------------------------------------
# Extreme.XOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ExtremeXOSProfile


class Script(BaseGetARP[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_arp"

    rx_line = re.compile(
        r"^\S+\s+(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+\d+\s+\S+\s+(?P<interface>\S+).+$"
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast("list[GetARPItem]", self.cli("sh iparp", list_re=self.rx_line))
