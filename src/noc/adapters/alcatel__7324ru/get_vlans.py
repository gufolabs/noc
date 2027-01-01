# ----------------------------------------------------------------------
# Alcatel.7324RU.get_vlans
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import Alcatel7324RUProfile


class Script(BaseGetVlans[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_vlans"

    rx_vlan = re.compile(
        r"\s*(?P<vid>\d+)"
        r"\s*(?P<vname>[A-Za-z0-9\-\.]+)\n"
        r"(([ 0-9]+)\n)?[ ]+(?P<vstatus>enabled|disabled)[ 0-9]+\n"
        r"([ \-xnf]+)\n[ ]+(?P<portmask>[\-tu]+)\s*"
        r"(?P<uplinkmask>[\-tu]*)",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        v = self.cli("switch vlan show *")
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vid")), "name": match.group("vname")}
                for match in self.rx_vlan.finditer(v)
                if match.group("vstatus") == "enabled"
            ],
        )
