# ---------------------------------------------------------------------
# Alcatel.TIMOS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import AlcatelTIMOSProfile


class Script(BaseGetFQDN[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_fqdn"
