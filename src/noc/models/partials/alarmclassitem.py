# ---------------------------------------------------------------------
# AlarmClassItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
)

# NOC modules
from noc.models.alarmclass import AlarmClass


class AlarmClassItem(EmbeddedDocument):
    alarm_class = ReferenceField(AlarmClass)
