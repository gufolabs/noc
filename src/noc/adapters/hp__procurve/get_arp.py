# ---------------------------------------------------------------------
# HP.ProCurve.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HPProCurveProfile

rx_line = re.compile(
    r"^\s*(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>[0-9a-f]{6}-[0-9a-f]{6})\s+(?:[Dd]ynamic|[Ss]tatic)\s+(?P<interface>\S+)"
)


class Script(BaseGetARP[HPProCurveProfile]):
    name = "HP.ProCurve.get_arp"

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        return cast("list[GetARPItem]", self.cli("show arp", list_re=rx_line))
