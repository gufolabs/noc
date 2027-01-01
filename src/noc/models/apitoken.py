# ----------------------------------------------------------------------
# APIToken model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class APIToken(ModelIdMixin, Document):
    meta = {
        "collection": "apitokens",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("type", "user")],
    }
    _model_id = "main.APIToken"

    type = StringField(choices=[("noc-gitlab-api", "NOC Gitlab API")])  # ty: ignore[invalid-argument-type]
    user = IntField()
    token = StringField()

    def __str__(self) -> str:
        return f"{self.type}:{self.user}"
