# ---------------------------------------------------------------------
# Generic.Host.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections import defaultdict

# NOC modules
from noc.core.adapters.igetportchannel import BaseGetPortchannel, GetPortchannelItem
from noc.core.mib import mib

from .profile import GenericHostProfile


class Script(BaseGetPortchannel[GenericHostProfile]):
    name = "Generic.Host.get_portchannel"
    cache = True
    requires = []

    MAX_GETNEXT_RETIRES = 0

    def execute_snmp(self, **kwargs) -> list[GetPortchannelItem]:
        r = defaultdict(list)
        names = {x: y for y, x in self.scripts.get_ifindexes().items()}
        for ifindex, sel_pc, att_pc in self.snmp.get_tables(
            [
                mib["IEEE8023-LAG-MIB::dot3adAggPortSelectedAggID"],
                mib["IEEE8023-LAG-MIB::dot3adAggPortAttachedAggID"],
            ]
        ):
            if att_pc and att_pc != int(ifindex):
                if sel_pc > 0 and int(att_pc) in names:
                    r[names[int(att_pc)]].append(names[int(ifindex)])
                elif int(att_pc) not in names:
                    self.logger.warning("Unknown ifindex '%s' for aggregated interface", att_pc)
        return [{"interface": pc, "type": "L", "members": r[pc]} for pc in r]
