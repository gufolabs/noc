# ---------------------------------------------------------------------
# EdgeCore.ES.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import EdgeCoreESProfile


class Script(BaseGetARP[EdgeCoreESProfile]):
    name = "EdgeCore.ES.get_arp"
    rx_line_4612 = re.compile(
        r"(?P<ip>\d+\.\S+)\s+(?P<mac>[0-9a-f]\S+)\s+\S+\s+(?P<interface>\d+)$",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )
    rx_line = re.compile(
        r"^(?P<ip>\d+\.\S+)\s+(?P<mac>[0-9a-f]\S+)\s+(?P<interface>\S+)\s+",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        if self.is_platform_4612:
            # return self.cli("show arp",list_re=self.rx_line_4612)
            arp = self.cli("show arp")
            return cast(
                "list[GetARPItem]",
                [
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": "Vlan " + match.group("interface"),
                    }
                    for match in self.rx_line_4612.finditer(arp)
                ],
            )
        try:
            return cast("list[GetARPItem]", self.cli("show arp", list_re=self.rx_line))
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
