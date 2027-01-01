# ----------------------------------------------------------------------
# Alcatel.TIMOS.get_portchannel
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import AlcatelTIMOSProfile


class Script(BaseGetPortchannel[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_portchannel"

    rx_lag = re.compile(r"^(?P<number>\d+)\s+up\s+(?P<opr>up|down)\s+", re.MULTILINE)
    rx_port = re.compile(r"^(\d+\(e\))?\s+(?P<port>\d+/\d+/\d+)\s+(?P<adm>up|down)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        try:
            v = self.cli("show lag")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = []
        for match in self.rx_lag.finditer(v):
            i = {"interface": f"lag-{match.group('number')}", "members": [], "type": "L"}
            c = self.cli(f"show lag {match.group('number')} port")
            for match1 in self.rx_port.finditer(c):
                i["members"].append(match1.group("port"))
            r.append(i)
        return cast("list[GetPortchannelItem]", r)
