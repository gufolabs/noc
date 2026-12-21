# ---------------------------------------------------------------------
# SyntaxAlias model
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


class SyntaxAlias(ModelIdMixin, Document):
    meta = {
        "collection": "syntaxaliases",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "fm.SyntaxAlias"

    _json_collection = CollectionConfig(
        name="fm.syntaxaliases",
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    syntax = DictField(required=False)
    uuid = UUIDField(binary=True)
    # Lookup cache
    cache = None

    def __str__(self):
        return self.name

    @classmethod
    def rewrite(cls, name, syntax):
        if cls.cache is None:
            cls.cache = {o.name: o.syntax for o in cls.objects.all()}
        return cls.cache.get(name, syntax)

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": self.uuid,
                "syntax": self.syntax,
            },
            order=["name", "$collection", "uuid", "syntax"],
        )
