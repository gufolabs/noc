# ---------------------------------------------------------------------
# Juniper.JUNOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import JuniperJUNOSProfile


class Script(BaseGetARP[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_arp"

    rx_line = re.compile(
        r"^(?P<mac>[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:"
        r"[0-9a-f]{2}:[0-9a-f]{2})\s+"
        r"(?P<ip>\d+\.\d+\.\d+\.\d+)\s+"
        r"(?P<interface>\S+)"
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        if not vrf:
            vrf = "default"
        return cast(
            "list[GetARPItem]",
            self.cli(f"show arp no-resolve vpn {vrf} | except demux", list_re=self.rx_line),
        )
