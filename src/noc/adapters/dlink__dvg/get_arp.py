# ---------------------------------------------------------------------
# DLink.DVG.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP

from .profile import DLinkDVGProfile


class Script(BaseGetARP[DLinkDVGProfile]):
    name = "DLink.DVG.get_arp"
    cache = True
