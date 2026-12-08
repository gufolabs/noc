# ---------------------------------------------------------------------
# AcmePacket.NetNet.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces

from .profile import AcmePacketNetNetProfile


class Script(BaseGetInterfaces[AcmePacketNetNetProfile]):
    name = "AcmePacket.NetNet.get_interfaces"

    MAX_REPETITIONS = 20
    MAX_GETNEXT_RETIRES = 1

    def get_switchport(self):
        return {}

    def get_portchannels(self):
        return {}

    def get_ip_ifaces(self):
        # Stuck SNMP when getting oids
        return {}
