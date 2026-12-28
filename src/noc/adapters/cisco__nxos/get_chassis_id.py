# #----------------------------------------------------------------------
# Cisco.NXOS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC

from .profile import CiscoNXOSProfile


class Script(BaseGetChassisID[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_chassis_id"
    cache = True

    rx_mac = re.compile(
        r"\s+MAC\s+Addresses\s+:\s+(?P<base>\S+)\n\s+Number\s+of\s+MACs\s+:\s+(?P<count>\d+)\n",
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any):
        try:
            v = self.cli("show sprom backplane | include MAC")
        except self.CLISyntaxError:
            try:
                v = self.cli("show sprom backplane 1 | include MAC")
            except self.CLISyntaxError as e:
                raise self.NotSupportedError from e
        with suppress(self.CLISyntaxError):
            v += "\n" + self.cli("show sprom fex all | include MAC")

        r = []
        for match in self.rx_mac.finditer(v):
            base = match.group("base")
            count = int(match.group("count"))
            if count == 0:
                continue
            r.append({"first_chassis_mac": base, "last_chassis_mac": MAC(base).shift(count - 1)})

        return r
