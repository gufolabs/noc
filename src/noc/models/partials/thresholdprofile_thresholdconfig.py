# ----------------------------------------------------------------------
# ThresholdConfig
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    FloatField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.models.alarmclass import AlarmClass
from noc.models.eventclass import EventClass
from noc.models.handler import Handler
from noc.models.template import Template


class ThresholdConfig(EmbeddedDocument):
    # Open condition
    op = StringField(choices=["<", "<=", ">=", ">"])
    value = FloatField()
    # Closing condition
    clear_op = StringField(choices=["<", "<=", ">=", ">"])
    clear_value = FloatField()
    # Umbrella alarm class
    alarm_class = PlainReferenceField(AlarmClass)
    # Send event to correlator
    open_event_class = PlainReferenceField(EventClass)
    close_event_class = PlainReferenceField(EventClass)
    # Handlers to call on open and close thresholds
    open_handler = PlainReferenceField(Handler)
    close_handler = PlainReferenceField(Handler)
    template = ForeignKeyField(Template)

    def __str__(self):
        return f"{self.op} {self.value} {self.clear_op} {self.clear_value}"

    def is_open_match(self, value):
        """
        Check if threshold profile is matched for open condition
        """
        return (
            (self.op == "<" and value < self.value)
            or (self.op == "<=" and value <= self.value)
            or (self.op == ">=" and value >= self.value)
            or (self.op == ">" and value > self.value)
        )

    def is_clear_match(self, value):
        """
        Check if threshold profile is matched for clear condition
        """
        return (
            (self.clear_op == "<" and value < self.clear_value)
            or (self.clear_op == "<=" and value <= self.clear_value)
            or (self.clear_op == ">=" and value >= self.clear_value)
            or (self.clear_op == ">" and value > self.clear_value)
        )

    @property
    def name(self):
        return f"{self.op} {self.value} {self.clear_op} {self.clear_value}"

    def to_json(self):
        v = {
            "op": self.op,
            "value": self.value,
            "clear_op": self.clear_op,
            "clear_value": self.clear_value,
        }
        if self.alarm_class:
            v["alarm_class__name"] = str(self.alarm_class.name)
        if self.open_event_class:
            v["open_event_class__name"] = str(self.open_event_class.name)
        if self.close_event_class:
            v["close_event_class__name"] = str(self.close_event_class.name)
        if self.open_handler:
            v["open_handler__name"] = str(self.open_handler.name)
        if self.close_handler:
            v["close_handler__name"] = str(self.close_handler.name)
        if self.template:
            v["template__name"] = str(self.template.name)
        return v
