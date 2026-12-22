# ----------------------------------------------------------------------
# AlarmStatusRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.alarmseverity import AlarmSeverity
from noc.models.types.servicestatus import Status


class AlarmStatusRule(EmbeddedDocument):
    """
    Mapping Alarm to Service Status
    Attributes:
        alarm_class_template: Condition by Alarm Class Name Regex
        min_severity: Minimum Alarm Severity for match
        max_severity: Maximum Alarm Severity for match
        status: Set Service Status
    """

    alarm_class_template: str | None = StringField(required=False)
    allow_partial: bool = BooleanField(default=False)
    include_labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    affected_instance = BooleanField(default=False)  # Include ServiceInstance to
    required_reference = BooleanField(default=False)  # Required service component on Alarm
    min_severity: AlarmSeverity | None = PlainReferenceField(AlarmSeverity)  # Min Severity
    max_severity: AlarmSeverity | None = PlainReferenceField(AlarmSeverity)  # Max Severity
    # set_weight
    status = EnumField(Status, required=False)  # Default status by Severity

    def __str__(self):
        return f"{self.alarm_class_template or 'ANY'} (AF:{self.affected_instance}, RR:{self.required_reference})"

    def is_match(self, alarm, is_reference: bool = False) -> bool:
        """"""
        if self.required_reference and not is_reference:
            return False
        if self.min_severity and alarm.severity < self.min_severity.severity:
            return False
        if self.max_severity and alarm.severity > self.max_severity.severity:
            return False
        if self.allow_partial and self.alarm_class_template:
            return bool(re.match(self.alarm_class_template, alarm.alarm_class.name))
        if self.alarm_class_template:
            return self.alarm_class_template == alarm.alarm_class.name
        return not (self.include_labels and set(self.include_labels) - set(alarm.effective_labels))
