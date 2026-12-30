# ---------------------------------------------------------------------
# Cisco.IOSXR.get_oam_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_oam_status import BaseGetOAMStatus, GetOAMStatusItem

from .profile import CiscoIOSXRProfile


class Script(BaseGetOAMStatus[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_oam_status"

    rx_line = re.compile(
        r"^\s*(?P<interface>\S+)\s+"
        r"(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+"
        r"\S+\s+"
        r"\S+\s+"
        r"(?P<caps>\S+)\s*$",
        re.IGNORECASE,
    )

    def execute(self, **kwargs) -> list[GetOAMStatusItem]:
        r = []
        try:
            v = self.cli("show ethernet oam discovery brief")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for l in v.splitlines():
            match = self.rx_line.match(l)
            if match:
                iface = match.group("interface").strip()
                mac = match.group("mac")
                if mac == "-":
                    continue
                caps = []
                ic = match.group("caps")
                if "L" in ic:
                    caps.append("L")
                r.append({"interface": iface, "remote_mac": mac, "caps": caps})
        return cast("list[GetOAMStatusItem]", r)
