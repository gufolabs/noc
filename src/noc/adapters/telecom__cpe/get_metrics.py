# ---------------------------------------------------------------------
# Telecom.CPE.get_metrics
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_metrics import Script as GetMetricsScript
from noc.core.adapters.get_metrics import IGetMetrics


class Script(GetMetricsScript):
    name = "Telecom.CPE.get_metrics"
    interface = IGetMetrics
