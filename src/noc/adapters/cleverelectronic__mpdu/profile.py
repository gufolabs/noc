# ----------------------------------------------------------------------
# Vendor: Shenzhen Clever Electronic
# OS:     MPDU
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.profile.base import BaseProfile


class CleverElectronicMPDUProfile(BaseProfile):
    name = "CleverElectronic.MPDU"

    INTERFACE_TYPES = {
        6: "physical",  # ethernetCsmacd
        24: "loopback",  # softwareLoopback
    }

    def get_interface_type(self, name):
        return self.INTERFACE_TYPES.get(name)
