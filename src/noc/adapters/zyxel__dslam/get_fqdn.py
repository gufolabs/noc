# ---------------------------------------------------------------------
# Zyxel.MSAN.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import ZyxelDSLAMProfile


class Script(BaseGetFQDN[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_fqdn"
