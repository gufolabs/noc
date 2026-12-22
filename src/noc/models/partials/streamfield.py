# ----------------------------------------------------------------------
# StreamField
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, ReferenceField, StringField

# NOC modules
from noc.models.metrictype import MetricType


class StreamField(EmbeddedDocument):
    meta = {"strict": False}
    metric_type = ReferenceField(MetricType, required=True)
    external_alias = StringField(default=False)
    expose_mx = BooleanField(default=True)
    expose_condition = BooleanField(default=False)
