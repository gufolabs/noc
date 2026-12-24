# ---------------------------------------------------------------------
# ActiveEvent model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import datetime as dt
import time
from typing import Any, ClassVar

# Third-party modules
from bson import ObjectId
from jinja2 import Template as Jinja2Template
from mongoengine.document import Document
from mongoengine.fields import (
    BinaryField,
    DateTimeField,
    DictField,
    EmbeddedDocumentListField,
    IntField,
    ListField,
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField, RawDictField

from .eventclass import EventClass
from .managedobject import ManagedObject
from .partials.eventlog import EventLog


class ActiveEvent(ModelIdMixin, DocumentByIdMixin, Document):
    """
    Event in the Active state
    """

    meta = {
        "collection": "events.active",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            "timestamp",
            "#reference",
            "alarms",
            ("timestamp", "event_class", "managed_object"),
            {"fields": ["expires"], "expireAfterSeconds": 0},
        ],
    }
    _model_id = "fm.ActiveEvent"
    status = "A"
    # Fields
    timestamp = DateTimeField(required=True)
    managed_object: ManagedObject = ForeignKeyField(ManagedObject, required=True)
    event_class: EventClass = PlainReferenceField(EventClass, required=True)
    start_timestamp = DateTimeField(required=True)
    repeats = IntField(required=True)
    source = StringField()
    raw_vars = RawDictField()
    resolved_vars = RawDictField()
    vars = DictField()
    log = EmbeddedDocumentListField(EventLog)
    reference = BinaryField(required=False)
    alarms = ListField(ObjectIdField())
    expires = DateTimeField(required=False)

    _id_l2_key: ClassVar[str | None] = "activeevent-%s"
    _id_l2_ttl: ClassVar[int | None] = 900

    def __str__(self) -> str:
        return f"{self.id}"

    def mark_as_new(self, message=None) -> None:
        """
        Move to new queue for reclassification
        @todo: Rename method to *reclassify*
        """
        # Third-party modules
        import orjson

        # NOC modules
        from noc.core.service.loader import get_service

        # if message is None:
        #    message = "Reclassification requested"
        # log = self.log + [EventLog(timestamp=datetime.datetime.now(),
        #                            from_status="A", to_status="N",
        #                            message=message)]
        data = {"source": self.source}
        data.update(self.raw_vars)
        msg = {
            "id": str(self.id),
            "ts": time.mktime(self.timestamp.timetuple()),
            "object": self.managed_object.id,
            "data": data,
        }
        stream, partition = self.managed_object.events_stream_and_partition
        svc = get_service()
        svc.publish(
            orjson.dumps(msg),
            stream=stream,
            partition=partition,
        )
        self.delete()

    def mark_as_failed(self, version, traceback):
        """
        Move event into events.failed
        """
        message = f"Failed to classify on NOC version {version}"
        log = [
            *self.log,
            EventLog(timestamp=dt.datetime.now(), from_status="N", to_status="F", message=message),
        ]
        e = FailedEvent(
            id=self.id,
            timestamp=self.timestamp,
            managed_object=self.managed_object,
            source=self.source,
            raw_vars=self.raw_vars,
            version=version,
            traceback=traceback,
            log=log,
        )
        e.save()
        self.delete()
        return e

    def mark_as_archived(self, message):
        log = [
            *self.log,
            EventLog(timestamp=dt.datetime.now(), from_status="A", to_status="S", message=message),
        ]
        e = ArchivedEvent(
            id=self.id,
            timestamp=self.timestamp,
            managed_object=self.managed_object,
            event_class=self.event_class,
            start_timestamp=self.start_timestamp,
            repeats=self.repeats,
            raw_vars=self.raw_vars,
            resolved_vars=self.resolved_vars,
            vars=self.vars,
            log=log,
            alarms=self.alarms,
        )
        e.save()
        self.delete()
        return e

    def drop(self) -> None:
        """
        Mark event to be dropped. Only for use from event trigger pyrule.
        All further operations on event may lead to unpredictable results.
        Event actually deleted by noc-classifier
        """
        self.id = None

    @property
    def to_drop(self):
        """
        Check event marked to be dropped
        """
        return self.id is None

    def log_message(self, message) -> None:
        self.log.append(
            EventLog(
                timestamp=dt.datetime.now(),
                from_status=self.status,
                to_status=self.status,
                message=message,
            )
        )
        self.save()

    @classmethod
    def log_suppression(cls, event_id: ObjectId, timestamp: dt.datetime) -> None:
        """
        Increase repeat count and update timestamp, if required
        """
        ActiveEvent._get_collection().update_one(
            {"_id": event_id}, {"$inc": {"repeats": 1}, "$set": {"timestamp": timestamp}}
        )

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

    @property
    def managed_object_id(self):
        """
        Hack to return managed_object.id without SQL lookup
        """
        o = self._data["managed_object"]
        if hasattr(o, "id"):
            return o.id
        return o

    def contribute_to_alarm(self, alarm) -> None:
        if alarm.id in self.alarms:
            return
        self._get_collection().update_one(
            {"_id": self.id}, {"$set": {"expires": None}, "$push": {"alarms": alarm.id}}
        )
        self.alarms.append(alarm.id)
        self.expires = None

    def do_not_dispose(self) -> None:
        """
        Skip dispose
        """
        self._do_not_dispose = True

    @property
    def to_dispose(self):
        if not self.event_class:
            return True
        if hasattr(self, "_do_not_dispose"):
            return False
        return len(self.event_class.disposition) > 0

    def set_hint(self, k: str, v: Any) -> None:
        if not hasattr(self, "_hints"):
            self._hints = {}
        self._hints[k] = v

    def get_hint(self, k: str) -> Any | None:
        h = getattr(self, "_hints", None)
        if not h:
            return None
        return h.get(k)

    @classmethod
    def create_from_dict(cls, d: dict):
        """
        Create instance from dict with data from clickhouse
        """
        return cls(
            id=d["id"],
            timestamp=dt.datetime.strptime(d["timestamp"], "%Y-%m-%d %H:%M:%S"),
            managed_object=ManagedObject.get_by_bi_id(d["managed_object_bi_id"]),
            event_class=EventClass.get_by_bi_id(d["event_class_bi_id"]),
            start_timestamp=dt.datetime.strptime(d["start_timestamp"], "%Y-%m-%d %H:%M:%S"),
            source=d["source"],
            raw_vars=d["raw_vars"],
            resolved_vars=d["resolved_vars"],
            vars=d["vars"],
            alarms=d["alarms"],
        )


# Avoid circular references
from .archivedevent import ArchivedEvent
from .failedevent import FailedEvent
