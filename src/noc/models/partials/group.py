# ---------------------------------------------------------------------
# Group
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.alarmclass import AlarmClass


class Group(EmbeddedDocument):
    # Group Alarm reference Template
    reference_template = StringField(default="")
    # Group Alarm Class (Group by default)
    alarm_class = PlainReferenceField(AlarmClass, required=False)
    # Group Title template
    title_template = StringField(default="")
    # Minimum amount of alarms to create the group
    min_threshold = IntField(default=0, min_value=0)
    # Maximum amount of alarms to create the group
    max_threshold = IntField(default=1, min_value=0)
    # Correlation window in seconds to check min_threshold
    window = IntField(default=0, min_value=0)
    # Labels for set Group Alarm
    labels = ListField(StringField())

    def __str__(self):
        return f"{self.alarm_class or ''}/{self.title_template or ''}: {self.reference_template}"

    def get_config(self) -> dict[str, Any]:
        """"""
        return {
            "reference_template": self.reference_template,
            "alarm_class": str(self.alarm_class.id) if self.alarm_class else None,
            "title_template": self.title_template,
            "min_threshold": self.min_threshold,
            "max_threshold": self.max_threshold,
            "window": self.window,
            "labels": list(self.labels),
        }
