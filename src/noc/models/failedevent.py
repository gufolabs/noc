# ---------------------------------------------------------------------
# FailedEvent model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import time

# Third-party modules
import orjson
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, EmbeddedDocumentListField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, RawDictField

from .managedobject import ManagedObject
from .partials.eventlog import EventLog


class FailedEvent(ModelIdMixin, Document):
    """
    Events that caused noc-classifier traceback
    """

    meta = {"collection": "events.failed", "strict": False, "auto_create_index": False}
    _model_id = "fm.FailedEvent"
    status = "F"
    # Fields
    timestamp = DateTimeField(required=True)
    managed_object: ManagedObject = ForeignKeyField(ManagedObject, required=True)
    source = StringField()
    raw_vars = RawDictField(required=True)
    # NOC version caused traceback
    version = StringField(required=True)
    traceback = StringField()
    log = EmbeddedDocumentListField(EventLog)

    def __str__(self) -> str:
        return f"{self.id}"

    def mark_as_new(self, message=None) -> None:
        """
        Move to unclassified queue
        """
        # NOC modules
        from noc.core.service.pub import publish

        data = {"source": self.source}
        data.update(self.raw_vars)
        msg = {
            "id": str(self.id),
            "ts": time.mktime(self.timestamp.timetuple()),
            "object": self.managed_object.id,
            "data": data,
        }
        stream, partition = self.managed_object.events_stream_and_partition
        publish(
            orjson.dumps(msg),
            stream=stream,
            partition=partition,
        )

        self.delete()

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
