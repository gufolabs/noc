# ---------------------------------------------------------------------
# AlarmFilter
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.alarmclass import AlarmClass
from noc.models.alarmseverity import AlarmSeverity


class AlarmFilter(EmbeddedDocument):
    labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    alarm_class = ListField(ReferenceField(AlarmClass))
    min_severity = AlarmSeverity
