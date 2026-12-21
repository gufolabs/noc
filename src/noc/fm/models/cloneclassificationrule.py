# ---------------------------------------------------------------------
# CloneClassificationRule management
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from pathlib import Path

# Third-party modules
from mongoengine import fields
from mongoengine.document import Document

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json


class CloneClassificationRule(ModelIdMixin, Document):
    """
    Classification rules cloning
    """

    meta = {
        "collection": "cloneclassificationrules",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "fm.CloneClassificationRule"

    _json_collection = CollectionConfig(
        name="fm.cloneclassificationrules",
        depends_on=["fm.eventclassificationrules"],
    )

    name = fields.StringField(unique=True, required=True)
    uuid = fields.UUIDField(binary=True)
    re = fields.StringField(default="^.*$")
    key_re = fields.StringField(default="^.*$")
    value_re = fields.StringField(default="^.*$")
    rewrite_from = fields.StringField()
    rewrite_to = fields.StringField()

    def __str__(self):
        return self.name

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": self.uuid,
                "re": self.re,
                "key_re": self.key_re,
                "value_re": self.value_re,
                "rewrite_from": self.rewrite_from,
                "rewrite_to": self.rewrite_to,
            },
            order=["name", "uuid", "re", "key_re", "value_re", "rewrite_from", "rewrite_to"],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)
