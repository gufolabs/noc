# ---------------------------------------------------------------------
# ZTE.ZXDSL98xx.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import ZTEZXDSL98xxProfile


class Script(BaseGetFQDN[ZTEZXDSL98xxProfile]):
    name = "ZTE.ZXDSL98xx.get_fqdn"
