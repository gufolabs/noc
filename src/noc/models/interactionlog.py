# ---------------------------------------------------------------------
# Interaction Log
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, EnumField, IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.models.cfginteractions import Interaction


class InteractionLog(ModelIdMixin, Document):
    meta = {
        "collection": "interaction",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("object", "-timestamp"), {"fields": ["expire"], "expireAfterSeconds": 0}],
    }
    _model_id = "sa.InteractionLog"

    timestamp = DateTimeField()
    expire = DateTimeField()
    object = IntField()
    user = StringField()
    op = EnumField(Interaction)
    text = StringField()

    def __str__(self) -> str:
        return str(self.id)
