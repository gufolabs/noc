# ---------------------------------------------------------------------
# Zyxel.MSAN.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import ZyxelMSANProfile


class Script(BaseGetVlans[ZyxelMSANProfile]):
    name = "Zyxel.MSAN.get_vlans"
    cache = True

    rx_vlan1 = re.compile(
        r"^\s*(?P<vlan_id>\d+)\s+\S+\s+\S+(\s+[XF]+)?\s*(?P<name>.*)$", re.MULTILINE
    )
    rx_vlan2 = re.compile(r"^\s*(?P<vlan_id>\d+)\s+(?P<name>.+)\s*$", re.MULTILINE)
    rx_vlan3 = re.compile(r"^\s*(?P<vlan_id>\d+)\s+V\s*$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        with suppress(self.CLISyntaxError):
            v = self.cli("vlan show", cached=True)
            for match in self.rx_vlan1.finditer(v):
                vid = int(match.group("vlan_id"))
                if vid == 1:
                    continue
                name = match.group("name")
                if name != "":
                    r.append({"vlan_id": vid, "name": name})
                else:
                    r.append({"vlan_id": vid})
            return cast("list[GetVlansItem]", r)
        try:
            v = self.cli("switch vlan show *")
        except self.CLISyntaxError:
            try:
                v = self.cli("vlan1q vlan status")
            except self.CLISyntaxError:
                v = ""
        if v:
            for match in self.rx_vlan2.finditer(v):
                vid = int(match.group("vlan_id"))
                if vid == 1:
                    continue
                name = match.group("name")
                if not name.startswith("-"):
                    r.append({"vlan_id": vid, "name": name})
                else:
                    r.append({"vlan_id": vid})
            return cast("list[GetVlansItem]", r)
        try:
            v = self.cli("lcman svlan show", cached=True)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for match in self.rx_vlan3.finditer(v):
            vid = int(match.group("vlan_id"))
            if vid == 1:
                continue
            r.append({"vlan_id": vid})
        return cast("list[GetVlansItem]", r)
