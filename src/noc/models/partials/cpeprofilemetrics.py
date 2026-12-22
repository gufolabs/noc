# ----------------------------------------------------------------------
# CPEProfileMetrics
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    IntField,
    ReferenceField,
)

# NOC modules
from noc.models.metrictype import MetricType


class CPEProfileMetrics(EmbeddedDocument):
    meta = {"strict": False}
    metric_type = ReferenceField(MetricType, required=True)
    # Metric collection settings
    # Send metrics to persistent store
    is_stored = BooleanField(default=True)
    # Interval for collecter metrics
    interval = IntField(min_value=0)

    def __str__(self):
        return f"{self.metric_type} /({self.is_stored})"
