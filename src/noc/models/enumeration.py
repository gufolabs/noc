# ---------------------------------------------------------------------
# Enumeration model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from pathlib import Path

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DictField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json


class Enumeration(ModelIdMixin, Document):
    meta = {
        "collection": "enumerations",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "fm.Enumeration"

    _json_collection = CollectionConfig(
        name="fm.enumerations",
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    uuid = UUIDField(binary=True)
    values = DictField()  # value -> [possible combinations]

    def __str__(self):
        return self.name

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": self.uuid,
                "values": self.values,
            },
            order=["name", "$collection", "uuid"],
        )
