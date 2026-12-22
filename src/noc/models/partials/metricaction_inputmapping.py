# ---------------------------------------------------------------------
# InputMapping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.metrictype import MetricType


class InputMapping(EmbeddedDocument):
    metric_type: MetricType = PlainReferenceField(MetricType)
    input_name = StringField(default="in")

    @property
    def json_data(self) -> dict[str, Any]:
        return {"metric_type__name": self.metric_type.name, "input_name": self.input_name}

    @property
    def config(self) -> dict[str, str]:
        return {
            "input_name": self.input_name,
            "probe_id": self.metric_type.field_name,
            "sender_id": self.metric_type.scope.table_name,
        }
