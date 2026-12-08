# ---------------------------------------------------------------------
# Telecom.CPE.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import TelecomCPEProfile


class Script(BaseGetFQDN[TelecomCPEProfile]):
    name = "Telecom.CPE.get_fqdn"
