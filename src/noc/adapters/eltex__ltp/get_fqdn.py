# ---------------------------------------------------------------------
# Eltex.LTP.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import EltexLTPProfile


class Script(BaseGetFQDN[EltexLTPProfile]):
    name = "Eltex.LTP.get_fqdn"
