# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import ZyxelZyNOSProfile


class Script(BaseGetPortchannel[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_portchannel"

    # 3.70 firmware
    rx_spaces = re.compile(r"\s+")
    rx_trunk_370 = re.compile(
        r"^Group ID\s+(?P<trunk>\d+):\s+active\s*.\s*Member number:\s+\d+\s+Member:(?P<ports>(\d+\s+)*)$",
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )

    def execute_370(self):
        return [
            {
                "interface": f"T{match.group('trunk')}",
                "type": "L",  # @todo: type detection is not implemented yet
                "members": self.expand_rangelist(
                    self.rx_spaces.sub(",", match.group("ports").strip())
                ),
            }
            for match in self.rx_trunk_370.finditer(self.cli("show trunk"))
        ]

    # other versions
    rx_trunk = re.compile(
        r"^Group ID\s+T?(?P<trunk>\d+):\s+active\s*\n"
        r"(^\s*Criteria\s+:\s+\S+\s*\n)?"
        r"^\s*Status:\s+(?P<lacp>(Static|LACP))\s*\n"
        r"^\s*Member number:\s+\d+\s+Member:(?P<ports>(\d+\s+)*)\s*$",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute_other(self):
        return [
            {
                "interface": f"T{match.group('trunk')}",
                "type": "L" if match.group("lacp").lower() == "lacp" else "S",
                "members": self.expand_rangelist(
                    self.rx_spaces.sub(",", match.group("ports").strip())
                ),
            }
            for match in self.rx_trunk.finditer(self.cli("show trunk"))
        ]

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        if self.match_version(version__startswith="3.70"):
            return self.execute_370()
        return self.execute_other()
