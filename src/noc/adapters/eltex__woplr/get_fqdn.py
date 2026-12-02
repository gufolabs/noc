# ---------------------------------------------------------------------
# Eltex.WOPLR.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import EltexWOPLRProfile


class Script(BaseGetFQDN[EltexWOPLRProfile]):
    name = "Eltex.WOPLR.get_fqdn"
