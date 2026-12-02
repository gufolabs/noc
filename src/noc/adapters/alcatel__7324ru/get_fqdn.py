# ---------------------------------------------------------------------
# Alcatel.7324RU.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import Alcatel7324RUProfile


class Script(BaseGetFQDN[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_fqdn"
