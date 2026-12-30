# ---------------------------------------------------------------------
# DLink.DxS.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import DLinkDFLProfile


class Script(BasePing[DLinkDFLProfile]):
    name = "DLink.DFL.ping"
    rx_result = re.compile(
        r"^\s*Ping Results:\s*Sent:\s*(?P<count>\d+),\s*Received:\s*(?P<succes>\d+)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    def execute(
        self, address, count=None, source_address=None, size=None, df=None, **kwargs: Any
    ) -> Ping:
        cmd = f"ping {address}"
        if count:
            cmd += f" -count={int(count)}"
        else:
            cmd += " -count=5"
        if source_address:
            cmd += f" -srcip={source_address}"
        if size:
            cmd += f" -length={size}"

        result = self.cli(cmd)
        match = self.ensure_search(self.rx_result, result)
        return cast("Ping", match.groupdict())
