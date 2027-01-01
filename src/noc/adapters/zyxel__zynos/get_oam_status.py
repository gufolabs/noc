# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_oam_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_oam_status import BaseGetOAMStatus, GetOAMStatusItem

from .profile import ZyxelZyNOSProfile


class Script(BaseGetOAMStatus[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_oam_status"

    rx_line = re.compile(
        r"^(?P<interface>\S+)\s+\S+\s+(?P<mac>[0-9a-f:]+)\s+\S+\s+\S+\s*(?P<caps>[RLU\s]*)$",
        re.MULTILINE,
    )

    def execute(self, **kwargs) -> list[GetOAMStatusItem]:
        r = []
        try:
            cmd = self.cli("show ethernet oam summary")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for match in self.rx_line.finditer(cmd):
            iface = match.group("interface")
            mac = match.group("mac")
            caps = []
            ic = match.group("caps")
            if "L" in ic:
                caps.append("L")
            if "R" in ic:
                caps.append("R")
            if "U" in ic:
                caps.append("U")
            r.append({"interface": iface, "remote_mac": mac, "caps": caps})
        return cast("list[GetOAMStatusItem]", r)
