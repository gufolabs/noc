# ---------------------------------------------------------------------
# ThresholdConfig
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    FloatField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.alarmclass import AlarmClass


class ThresholdConfig(EmbeddedDocument):
    # Open condition
    op = StringField(choices=["<", "<=", ">=", ">"])
    value = FloatField(default=1.0, null=True)
    # Closing condition
    clear_value = FloatField(default=None, null=True)
    # Alarm class
    alarm_class = PlainReferenceField(AlarmClass)
    alarm_labels = ListField(StringField())

    def get_config(self):
        r = {"op": self.op, "value": self.value}
        if self.clear_value:
            r["clear_value"] = self.clear_value
        if self.alarm_class:
            r["alarm_class"] = self.alarm_class.name
        if self.alarm_labels:
            r["alarm_labels"] = list(self.alarm_labels)
        return r
