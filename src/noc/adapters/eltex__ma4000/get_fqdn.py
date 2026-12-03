# ---------------------------------------------------------------------
# Eltex.MA4000.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import EltexMA4000Profile


class Script(BaseGetFQDN[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_fqdn"
