# ---------------------------------------------------------------
# Huawei.VRP.get_oam_status
# ---------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_oam_status import BaseGetOAMStatus, GetOAMStatusItem
from noc.core.interface.parameter import (
    MACAddressParameter,
)

from .profile import HuaweiVRPProfile


class Script(BaseGetOAMStatus[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_oam_status"

    rx_line = re.compile(
        r"""
    \s+Interface:\s+(?P<interface>.+?)\n
    .+?
    Remote\sMAC:\s+(?P<mac>.+?)\n
    """,
        re.VERBOSE | re.DOTALL | re.MULTILINE,
    )
    oam_splitter = re.compile(r"\s+-{52}(?P<oam>.+?)Remote\sEFM", re.DOTALL | re.MULTILINE)

    def execute(self, **kwargs) -> list[GetOAMStatusItem]:
        r = []
        try:
            v = self.cli("display efm all")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        oams = self.oam_splitter.findall(v)
        if not oams:
            return []
        for l in oams:
            match = self.rx_line.match(l)
            if match:
                iface = match.group("interface").strip()
                mac = match.group("mac")
                try:
                    mac = MACAddressParameter().clean(mac)
                except ValueError:
                    continue
                r.append({"interface": iface, "remote_mac": mac, "caps": ["L"]})
        return cast("list[GetOAMStatusItem]", r)
