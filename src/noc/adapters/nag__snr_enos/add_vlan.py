# ---------------------------------------------------------------------
# NAG.SNR_eNOS.add_vlan
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.iaddvlan import BaseAddVlan

from .profile import NAGSNReNOSProfile


class Script(BaseAddVlan[NAGSNReNOSProfile]):
    name = "NAG.SNR_eNOS.add_vlan"

    def execute(self, vlan_id, name, tagged_ports=None) -> bool:
        raise NotImplementedError
