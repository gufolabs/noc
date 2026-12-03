# ---------------------------------------------------------------------
# EdgeCore.ES.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import EdgeCoreESProfile


class Script(BaseGetFQDN[EdgeCoreESProfile]):
    name = "EdgeCore.ES.get_fqdn"
