# ----------------------------------------------------------------------
# CHPolicy model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class CHPolicy(ModelIdMixin, Document):
    meta = {"collection": "chpolicies", "strict": False, "auto_create_index": False}
    _model_id = "main.CHPolicy"

    table = StringField(unique=True, required=True)
    is_active = BooleanField(default=True)
    ttl = IntField(default=0, required=True)

    def __str__(self) -> str:
        return self.table
