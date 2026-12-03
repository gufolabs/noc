# ---------------------------------------------------------------------
# Vendor: Cisco
# OS:     AireOS
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# NOC modules
from noc.core.profile.base import BaseProfile


class CiscoAireOSProfile(BaseProfile):
    name = "Cisco.AireOS"

    pattern_username = rb"^User:"
    pattern_more = [(rb"--More-- or \(q\)uit", b"\n")]
    pattern_prompt = rb"^\(Cisco Controller\)\s+>"
    requires_netmask_conversion = True
