# ----------------------------------------------------------------------
# Alcatel.7324RU.get_switchport
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from collections import defaultdict
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_switchport import BaseGetSwitchport, GetSwitchportItem
from noc.core.text import parse_table

from .profile import Alcatel7324RUProfile


class Script(BaseGetSwitchport[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_switchport"

    rx_vlan = re.compile(
        r"[ ]*(?P<vid>\d+)[ ]*(?P<vname>[A-Za-z0-9\-\.]+)\n"
        r"(([ 0-9]+)\n)?[ ]+(?P<vstatus>enabled|disabled)[ 0-9]+\n"
        r"([ \-xnf]+)\n[ ]+(?P<portmask>[\-tu]+)"
        r"[ ]*(?P<uplinkmask>[\-tu]*)",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute(self, **kwargs: Any) -> list[GetSwitchportItem]:
        tagged = defaultdict(list)
        # untagged = defaultdict(list)
        va = self.cli("adsl pvc show")
        vl = self.cli("switch vlan show *")
        r = [
            {"interface": line[0], "untagged": line[3], "tagged": [], "members": []}
            for line in parse_table(va)
        ]
        for match in self.rx_vlan.finditer(vl):
            up = 0
            if match.group("vstatus") == "enabled":
                for i in match.group("uplinkmask"):
                    up += 1
                    if i == "T":
                        tagged[up].append(match.group("vid"))
                    # if i == "U":
                    # untagged[up]+=[match.group("vid")]
        r.extend(
            {
                "interface": "enet" + str(i + 1),
                "802.1Q Enabled": True,
                # "untagged": untagged[i+1],
                "tagged": tagged[i + 1],
                "members": [],
            }
            for i in range(up)
        )
        return cast("list[GetSwitchportItem]", r)
