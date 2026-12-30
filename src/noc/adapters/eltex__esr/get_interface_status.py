# ---------------------------------------------------------------------
# Eltex.ESR.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem
from noc.core.text import parse_table

from .profile import EltexESRProfile


class Script(BaseGetInterfaceStatus[EltexESRProfile]):
    name = "Eltex.ESR.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        c = self.cli("show interfaces status", cached=True)
        # ESR-12V ver.1.0.9 produce random empty lines
        c = "\n".join(s for s in c.split("\n") if s)
        for line in parse_table(c, allow_wrap=True):
            iface = line[0]
            lstate = line[2]
            if (interface is not None) and (interface != iface):
                continue
            r.append({"interface": iface, "status": lstate == "Up"})
        return cast("list[GetInterfaceStatusItem]", r)
