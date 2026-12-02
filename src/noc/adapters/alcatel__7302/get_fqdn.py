# ---------------------------------------------------------------------
# Alcatel.7302.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import Alcatel7302Profile


class Script(BaseGetFQDN[Alcatel7302Profile]):
    name = "Alcatel.7302.get_fqdn"
