# ---------------------------------------------------------------------
# AlarmClassConfig model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .alarmclass import AlarmClass


class AlarmClassConfig(ModelIdMixin, Document):
    """
    Alarm class
    """

    meta = {"collection": "alarmclassconfigs", "strict": False, "auto_create_index": False}
    _model_id = "fm.AlarmClassConfig"

    alarm_class: AlarmClass = PlainReferenceField(AlarmClass, required=True, unique=True)
    notification_delay = IntField(required=False)
    control_time0 = IntField(required=False)
    control_time1 = IntField(required=False)
    control_timeN = IntField(required=False)

    def __str__(self) -> str:
        return self.alarm_class.name
