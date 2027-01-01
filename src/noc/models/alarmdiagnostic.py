# ---------------------------------------------------------------------
# AlarmDiagnostic model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import zlib

# Third-party modules
import bson
from mongoengine.document import Document
from mongoengine.fields import BinaryField, DateTimeField, ObjectIdField, StringField

# NOC modules
from noc.core.comp import smart_bytes
from noc.core.model.mixins.model_id.base import ModelIdMixin


class AlarmDiagnostic(ModelIdMixin, Document):
    meta = {
        "collection": "alarmdiagnostic",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["alarm"],
    }
    _model_id = "fm.AlarmDiagnostic"

    alarm = ObjectIdField()
    timestamp = DateTimeField(default=dt.datetime.now)
    expires = DateTimeField()
    state = StringField(choices=[("R", "On Raise"), ("C", "On Clear"), ("P", "On Periodic")])  # ty: ignore[invalid-argument-type]
    data = BinaryField()

    TTL = dt.timedelta(days=14)

    @classmethod
    def save_diagnostics(cls, alarm, diag, state) -> None:
        data = zlib.compress(b"\n\n".join(smart_bytes(d) for d in diag), 9)
        if state == "C":
            expires = dt.datetime.now() + cls.TTL
        else:
            expires = None
        AlarmDiagnostic(alarm=alarm.id, state=state, data=bson.Binary(data), expires=expires).save()

    @classmethod
    def get_diagnostics(cls, alarm):
        if hasattr(alarm, "id"):
            alarm = alarm.id
        return [
            {
                "timestamp": d.timestamp,
                "state": d.state,
                "data": zlib.decompress(d.data).decode(),
            }
            for d in AlarmDiagnostic.objects.filter(alarm=alarm).order_by("timestamp")
        ]

    @classmethod
    def clear_diagnostics(cls, alarm) -> None:
        if hasattr(alarm, "id"):
            alarm = alarm.id
        AlarmDiagnostic._get_collection().update_many(
            {"alarm": alarm}, {"$set": {"expires": dt.datetime.now() + cls.TTL}}
        )
