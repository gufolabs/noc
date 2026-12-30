# ---------------------------------------------------------------------
# ZTE.ZXA10.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ZTEZXA10Profile


class Script(BaseGetARP[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_arp"

    rx_arp = re.compile(
        r"^(?P<ip>\S+)\s+(?:\d+|\-|H|\d\d:\d\d:\d\d)\s+(?P<mac>[0-9a-f\.]+)\s+(?P<interface>\S+)",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        v = self.cli("show arp")
        return cast("list[GetARPItem]", [match.groupdict() for match in self.rx_arp.finditer(v)])
