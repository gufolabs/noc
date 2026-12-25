# ---------------------------------------------------------------------
# UserState model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class UserState(ModelIdMixin, Document):
    meta = {
        "collection": "userstate",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("user_id", "key")],
    }
    _model_id = "main.UserState"
    user_id = IntField()
    key = StringField()
    value = StringField()

    def __str__(self) -> str:
        return f"{self.user_id}: {self.key}"
