# ---------------------------------------------------------------------
# Vitesse.VSC.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import VitesseVSCProfile


class Script(BaseGetFQDN[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_fqdn"

    always_prefer = "S"
