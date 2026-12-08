# ---------------------------------------------------------------------
# TPLink.EAP.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import TPLinkEAPProfile


class Script(BaseGetFQDN[TPLinkEAPProfile]):
    name = "TPLink.EAP.get_fqdn"
