# ---------------------------------------------------------------------
# NAG.SNR.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans

from .profile import NAGSNRProfile


class Script(BaseGetVlans[NAGSNRProfile]):
    name = "NAG.SNR.get_vlans"
