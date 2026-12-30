# ---------------------------------------------------------------------
# Extreme.Summit200.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ExtremeSummit200Profile


class Script(BaseGetARP[ExtremeSummit200Profile]):
    name = "Extreme.Summit200.get_arp"
    rx_line = re.compile(
        r"^(?P<ip>\d+\.\S+)\s+(?P<mac>[0-9a-f]\S+)\s+\d+\s+\S+\s+(?P<interface>\S+)\s+",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        return cast("list[GetARPItem]", self.cli("show iparp", list_re=self.rx_line))
