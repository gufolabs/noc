# ---------------------------------------------------------------------
# Eltex.MES.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from collections import defaultdict
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem
from noc.core.mib import mib

from .profile import EltexMESProfile


class Script(BaseGetPortchannel[EltexMESProfile]):
    name = "Eltex.MES.get_portchannel"
    cache = True

    rx_lag = re.compile(
        r"^(?P<port>Po\d+)\s+(?P<type1>\S+):\s+(?P<interfaces1>\S+)(\s+(?P<type2>\S+):\s+(?P<interfaces2>\S+)$|$)",
        re.MULTILINE,
    )

    rx_lacp = re.compile(r"^\s+Attached Lag id:$", re.MULTILINE)

    def execute_snmp(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = defaultdict(list)
        names = {x: y for y, x in self.scripts.get_ifindexes().items()}
        for ifindex, sel_pc, att_pc in self.snmp.get_tables(
            [
                mib["IEEE8023-LAG-MIB::dot3adAggPortSelectedAggID"],
                mib["IEEE8023-LAG-MIB::dot3adAggPortAttachedAggID"],
            ]
        ):
            if att_pc:
                r[names[int(att_pc)]].append(names[int(ifindex)])
        return [{"interface": pc, "type": "L", "members": r[pc]} for pc in r if pc.startswith("Po")]

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        res = []
        if self.is_has_chgroup:
            cmd = self.cli("show interfaces channel-group", cached=True)
        else:
            cmd = self.cli("show interfaces port-channel", cached=True)
        for match in self.rx_lag.finditer(cmd):
            members = match.group("interfaces1").split(",")
            memb = []
            for iface in members:
                if "-" in iface:
                    mas = iface.split("/")
                    R = mas[2].split("-")
                    memb.extend(
                        mas[0] + "/" + mas[1] + "/" + str(i)
                        for i in range(int(R[0]), int(R[1]) + 1)
                    )
                else:
                    memb.append(iface)
            members2 = match.group("interfaces2")
            if members2:
                members2 = members2.split(",")
                for iface in members2:
                    if "-" in iface:
                        mas = iface.split("/")
                        R = mas[2].split("-")
                        memb.extend(
                            mas[0] + "/" + mas[1] + "/" + str(i)
                            for i in range(int(R[0]), int(R[1]) + 1)
                        )
                    else:
                        memb.append(iface)
            lacp = self.cli("show lacp Port-Channel")
            match_ = self.rx_lacp.search(lacp)
            if match_:
                l_type = "L"
            else:
                l_type = "S"
            res.append(
                {
                    "interface": match.group("port").lower(),
                    # "interface": match.group("port"),
                    "type": l_type,
                    "members": memb,
                }
            )
        return cast("list[GetPortchannelItem]", res)
