# ---------------------------------------------------------------------
# ConnectionRule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import EmbeddedDocumentListField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.prettyjson import to_json

from .partials.context import Context  # noqa: F401
from .partials.rule import Rule  # noqa: F401


@on_delete_check(check=[("inv.ObjectModel", "connection_rule")])
class ConnectionRule(ModelIdMixin, DocumentByIdMixin, CollectionMixin, Document):
    """
    Equipment vendor
    """

    meta = {
        "collection": "connectionrules",
        "strict": False,
        "auto_create_index": False,
        "indexes": [],
    }
    _model_id = "inv.ConnectionRule"

    _json_collection = CollectionConfig(
        name="inv.connectionrules",
        unique_fields=["name", "uuid"],
    )

    name = StringField(unique=True, required=True)
    description = StringField()
    context = EmbeddedDocumentListField(Context)
    rules = EmbeddedDocumentListField(Rule)
    uuid = UUIDField(binary=True)

    def __str__(self) -> str:
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "description": self.description,
            "context": [c.json_data for c in self.context],
            "rules": [c.json_data for c in self.rules],
        }

    def to_json(self) -> str:
        return to_json(
            self.json_data, order=["name", "$collection", "uuid", "description", "context", "rules"]
        )
