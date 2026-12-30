# ---------------------------------------------------------------------
# Iskratel.MSAN.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import IskratelMSANProfile


class Script(BaseGetARP[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+(?P<interface>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_line2 = re.compile(
        r"^(?P<mac>\S+)\s+(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<interface>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        try:
            c = self.cli("show arp")
            r.extend(match.groupdict() for match in self.rx_line.finditer(c))
        except self.CLISyntaxError:
            c = self.cli("show arp switch")
            r.extend(match.groupdict() for match in self.rx_line2.finditer(c))
        return cast("list[GetARPItem]", r)
