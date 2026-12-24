# ---------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    DateTimeField,
    DictField,
    FloatField,
    IntField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField

from .managedobject import ManagedObject


class Discovery(ModelIdMixin, Document):
    meta = {
        "collection": "schedules.inv.discovery",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "inv.Discovery"

    job_class = StringField(db_field="jcls")
    schedule = DictField()
    ts = DateTimeField(db_field="ts")
    last = DateTimeField()
    last_success = DateTimeField(db_field="st")
    last_duration = FloatField(db_field="ldur")
    last_status = StringField(db_field="ls")
    status = StringField(db_field="s")
    managed_object: ManagedObject | None = ForeignKeyField(ManagedObject, db_field="key")
    data = DictField()
    traceback = DictField()
    runs = IntField()
    faults = IntField(db_field="f")
    log = ListField()

    def __str__(self) -> str:
        return f"{self.managed_object}: {self.job_class}"
