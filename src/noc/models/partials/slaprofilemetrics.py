# ---------------------------------------------------------------------
# SLAProfileMetrics
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    IntField,
    ReferenceField,
)

# NOC modules
from noc.models.metrictype import MetricType


class SLAProfileMetrics(EmbeddedDocument):
    meta = {"strict": False}
    metric_type: MetricType = ReferenceField(MetricType, required=True)
    # Metric collection settings
    # Enable during box discovery
    # Send metrics to persistent store
    is_stored = BooleanField(default=True)
    # Threshold processing
    interval = IntField(default=300, min_value=0)
