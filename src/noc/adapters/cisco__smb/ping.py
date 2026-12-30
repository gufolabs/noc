# ----------------------------------------------------------------------
# Cisco.SMB.ping
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import CiscoSMBProfile


class Script(BasePing[CiscoSMBProfile]):
    name = "Cisco.SMB.ping"
    rx_result = re.compile(
        r"^(?P<count>\d+) packets transmitted, (?P<success>\d+) "
        r"packets received.*round-trip \(ms\) "
        r"min/avg/max = (?P<min>\d+)/(?P<avg>\d+)/(?P<max>\d+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(
        self, address=None, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping ip {address}"
        if count:
            cmd += f" count {int(count)}"
        if source_address:
            cmd += f" source {source_address}"
        if size:
            cmd += f" size {int(size)}"
        if df:
            # no such option in CLI:
            raise self.NotSupportedError
        pr = self.cli(cmd)
        match = self.ensure_search(self.rx_result, pr)
        return cast(
            "Ping",
            {
                "success": match.group("success"),
                "count": match.group("count"),
                "min": match.group("min"),
                "avg": match.group("avg"),
                "max": match.group("max"),
            },
        )
