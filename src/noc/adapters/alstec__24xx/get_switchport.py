# ---------------------------------------------------------------------
# Alstec.24xx.get_switchport
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_switchport import BaseGetSwitchport, GetSwitchportItem

from .profile import Alstec24xxProfile


class Script(BaseGetSwitchport[Alstec24xxProfile]):
    name = "Alstec.24xx.get_switchport"
    cache = True

    rx_vlan = re.compile(
        r"^interface (?P<port>\d+/\d+)\s*\n"
        r"(?:^no.+\n)*(^vlan pvid (?P<pvid>\d+)\s*$)?"
        r"(^vlan tagging (?P<tagged>\S+)\s*$)?",
        re.MULTILINE,
    )
    rx_split = re.compile(r"^interface (?P<port>\d+/\d+)\s*$", re.MULTILINE)
    rx_pvid = re.compile(r"vlan pvid (?P<pvid>\d+)\s*")
    rx_tagged = re.compile(r"vlan tagging (?P<tagged>\S+)\s*")

    def execute_cli(self, **kwargs: Any) -> list[GetSwitchportItem]:
        r = []
        c = self.scripts.get_config()
        ne = self.rx_split.split(c)
        for n in range(1, len(ne), 2):
            iface, body = ne[n : n + 2]
            r.append({"interface": iface, "tagged": [], "members": []})
            if self.rx_pvid.search(body):
                r[-1]["untagged"] = self.ensure_search(self.rx_pvid, body).group("pvid")
            if self.rx_tagged.search(body):
                r[-1]["tagged"] = self.expand_rangelist(
                    self.ensure_search(self.rx_tagged, body).group("tagged")
                )
        return cast("list[GetSwitchportItem]", r)
