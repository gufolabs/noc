# ---------------------------------------------------------------------
# ZTE.ZXR10.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import ZTEZXR10Profile


class Script(BaseGetFQDN[ZTEZXR10Profile]):
    name = "ZTE.ZXR10.get_fqdn"
    always_prefer = "S"
