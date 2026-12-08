# ----------------------------------------------------------------------
# Alcatel.AOS.get_metrics
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_metrics import Script as GetMetricsScript
from noc.core.adapters.get_metrics import IGetMetrics

from .oidrules.slot import SlotRule


class Script(GetMetricsScript):
    name = "Alcatel.AOS.get_metrics"
    interface = IGetMetrics

    OID_RULES = [SlotRule]
