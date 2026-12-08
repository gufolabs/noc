# ---------------------------------------------------------------------
# Dlink.DAS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import DLinkDASProfile


class Script(BaseGetFQDN[DLinkDASProfile]):
    name = "DLink.DAS.get_fqdn"
