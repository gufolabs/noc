# ---------------------------------------------------------------------
# NSN.TIMOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import NSNTIMOSProfile


class Script(BaseGetFQDN[NSNTIMOSProfile]):
    name = "NSN.TIMOS.get_fqdn"
