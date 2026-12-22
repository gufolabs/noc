# ---------------------------------------------------------------------
# AlarmConfig
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DictField,
    FloatField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.alarmclass import AlarmClass


class AlarmConfig(EmbeddedDocument):
    alarm_class: AlarmClass = PlainReferenceField(AlarmClass)
    reference = StringField()
    activation_level = FloatField(default=1.0)
    deactivation_level = FloatField(default=1.0)
    invert_condition = BooleanField(default=False)
    error_text_template = StringField()
    vars = DictField()

    @property
    def json_data(self) -> dict[str, Any]:
        r = {}
        if self.alarm_class:
            r["alarm_class__name"] = self.alarm_class.name
        if self.reference:
            r["reference"] = self.reference
        if self.activation_level != 1.0:
            r["activation_level"] = self.activation_level
        if self.deactivation_level != 1.0:
            r["deactivation_level"] = self.deactivation_level
        if self.invert_condition:
            r["invert_condition"] = self.invert_condition
        return r
