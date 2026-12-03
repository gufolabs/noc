# ---------------------------------------------------------------------
# Eltex.LTP16N.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import EltexLTP16NProfile


class Script(BaseGetFQDN[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_fqdn"
