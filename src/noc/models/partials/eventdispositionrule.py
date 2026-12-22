# ---------------------------------------------------------------------
# EventDispositionRule
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DictField,
    IntField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.alarmclass import AlarmClass


class EventDispositionRule(EmbeddedDocument):
    meta = {"strict": False}
    # Name, unique within event class
    name = StringField(required=True, default="dispose")
    # Python logical expression to check do the rules
    # applicable or not.
    condition = StringField(required=True, default="True")
    # Python logical expression to evaluate managed object
    managed_object = StringField(required=False)
    # What to do with disposed event:
    #    drop - delete and stop disposition
    #    ignore - stop disposition
    #    pyrule - execute pyrule
    #    raise - raise an alarm
    #    clear - clear alarm
    #
    action = StringField(
        required=True, choices=[(x, x) for x in ("drop", "ignore", "raise", "clear")]
    )
    # Applicable for actions: raise and clear
    alarm_class = PlainReferenceField(AlarmClass, required=False)
    # Additional condition. Raise or clear action
    # will be performed only if additional events occurred during time window
    combo_condition = StringField(
        required=False,
        default="none",
        choices=[
            (x, x)
            for x in (
                # Apply action immediately
                "none",
                # Apply when event firing rate
                # exceeds combo_count times during combo_window
                "frequency",
                # Apply action if event followed by all combo events
                # in strict order
                "sequence",
                # Apply action if event followed by all combo events
                # in no specific order
                "all",
                # Apply action if event followed by any of combo events
                "any",
            )
        ],
    )
    # Time window for combo events in seconds
    combo_window = IntField(required=False, default=0)
    # Applicable for frequency.
    combo_count = IntField(required=False, default=0)
    # Applicable for sequence, all and any combo_condition
    combo_event_classes = ListField(
        PlainReferenceField("fm.EventClass"), required=False, default=[]
    )
    # event var name -> alarm var name mappings
    # try to use direct mapping if not set explicitly
    var_mapping = DictField(required=False)
    # Stop event disposition if True or continue with next rule
    stop_disposition = BooleanField(required=False, default=True)

    def __str__(self):
        return f"{self.action}: {self.alarm_class.name}"

    def __eq__(self, other):
        for a in [
            "name",
            "condition",
            "action",
            "pyrule",
            "window",
            "var_mapping",
            "stop_disposition",
            "managed_object",
        ]:
            if hasattr(self, a) != hasattr(other, a):
                return False
            if hasattr(self, a) and getattr(self, a) != getattr(other, a):
                return False
        if self.alarm_class is None and other.alarm_class is None:
            return True
        return not (
            self.alarm_class is None
            or other.alarm_class is None
            or self.alarm_class.name != other.alarm_class.name
        )
