# ---------------------------------------------------------------------
# Ruckus.SmartZone.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig

from .profile import RuckusSmartZoneProfile


class Script(BaseGetConfig[RuckusSmartZoneProfile]):
    name = "Ruckus.SmartZone.get_config"
