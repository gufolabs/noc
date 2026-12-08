# ---------------------------------------------------------------------
# Sumavision.IPQAM.get_uptime
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_uptime import BaseGetUptime

from .profile import SumavisionIPQAMProfile


class Script(BaseGetUptime[SumavisionIPQAMProfile]):
    """
    Returns system uptime in seconds
    """

    name = "Sumavision.IPQAM.get_uptime"

    UPTIME_MULTIPLIER = 10000.0
