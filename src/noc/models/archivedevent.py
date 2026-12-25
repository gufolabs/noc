# ---------------------------------------------------------------------
# ArchivedEvent model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from jinja2 import Template as Jinja2Template
from mongoengine.document import Document
from mongoengine.fields import (
    DateTimeField,
    DictField,
    EmbeddedDocumentListField,
    IntField,
    ListField,
    ObjectIdField,
)

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField, RawDictField

from .eventclass import EventClass
from .managedobject import ManagedObject
from .partials.eventlog import EventLog


class ArchivedEvent(ModelIdMixin, Document):
    meta = {
        "collection": "events.archive",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["timestamp", "alarms"],
    }
    _model_id = "fm.ArchivedEvent"
    status = "S"

    timestamp = DateTimeField(required=True)
    managed_object: ManagedObject = ForeignKeyField(ManagedObject, required=True)
    event_class: EventClass = PlainReferenceField(EventClass, required=True)
    start_timestamp = DateTimeField(required=True)
    repeats = IntField(required=True)
    raw_vars = RawDictField()
    resolved_vars = RawDictField()
    vars = DictField()
    log = EmbeddedDocumentListField(EventLog)
    alarms = ListField(ObjectIdField())

    def __str__(self) -> str:
        return f"{self.id}"

    @property
    def duration(self):
        """
        Logged event duration in seconds
        """
        return (self.timestamp - self.start_timestamp).total_seconds()

    def get_template_vars(self):
        """
        Prepare template variables
        """
        vars = self.vars.copy()
        vars.update({"event": self})
        return vars

    @property
    def subject(self):
        s = Jinja2Template(self.event_class.subject_template).render(self.get_template_vars())
        if len(s) >= 255:
            s = s[:125] + " ... " + s[-125:]
        return s

    @property
    def body(self):
        return Jinja2Template(self.event_class.body_template).render(self.get_template_vars())
