# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ZyxelDSLAMProfile


class Script(BaseGetARP[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_arp"

    rx_arp1 = re.compile(
        r"^(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+\d+\s+(?P<mac>\S+)\s+"
        r"(?P<interface>\S+).*\n",
        re.MULTILINE,
    )
    rx_arp2 = re.compile(
        r"^(arp add ether\s+)?(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)(\s+#\s+\S+)?\s*\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        try:
            v = self.cli("ip arp show")
        except self.CLISyntaxError:
            v = self.cli("ip arp list")
        r.extend(match.groupdict() for match in self.rx_arp1.finditer(v))
        if not r:
            r.extend(match.groupdict() for match in self.rx_arp2.finditer(v))
        return cast("list[GetARPItem]", r)
