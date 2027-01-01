# ---------------------------------------------------------------------
# NAG.SNR_eNOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import NAGSNReNOSProfile


class Script(BaseGetARP[NAGSNReNOSProfile]):
    name = "NAG.SNR_eNOS.get_arp"
    cache = True

    rx_arp = re.compile(r"^(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+(?P<interface>\S+\d+)", re.MULTILINE)
    rx_arp2 = re.compile(
        r"^(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+\d+\s+(?P<interface>\S+\d+)", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        if self.is_foxgate_cli:
            v = self.cli("show arp all")
            r = [match.groupdict() for match in self.rx_arp2.finditer(v)]
        else:
            v = self.cli("show arp")
            r = [match.groupdict() for match in self.rx_arp.finditer(v)]
        return cast("list[GetARPItem]", r)
