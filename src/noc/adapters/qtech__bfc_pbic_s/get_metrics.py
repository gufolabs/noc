# ---------------------------------------------------------------------
# Qtech.BFC_PBIC_S.get_metrics
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_metrics import Script as GetMetricsScript
from noc.core.adapters.igetmetrics import IGetMetrics


class Script(GetMetricsScript):
    name = "Qtech.BFC_PBIC_S.get_metrics"
    interface = IGetMetrics
