# ----------------------------------------------------------------------
# MetricConfig
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from dataclasses import dataclass

from ..metrictype import MetricType


@dataclass
class MetricConfig:
    metric_type: MetricType
    is_stored: bool
    interval: int
