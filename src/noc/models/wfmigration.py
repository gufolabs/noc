# ----------------------------------------------------------------------
# Workflow Migration model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pathlib import Path
from typing import Any

# Third-party modules
from mongoengine.document import Document, EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    ReferenceField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json

from .state import State


class MigrationItem(EmbeddedDocument):
    from_state = ReferenceField(State)
    to_state = ReferenceField(State)
    is_active = BooleanField()
    description = StringField()

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "from_state__name": self.from_state.name,
            "to_state__name": self.to_state.name,
            "is_active": self.is_active,
            "description": self.description,
        }


class WFMigration(ModelIdMixin, Document):
    meta = {
        "collection": "wfmigrations",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "wf.WFMigration"

    _json_collection = CollectionConfig(
        name="wf.wfmigrations",
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    uuid = UUIDField(binary=True)
    description = StringField()
    migrations = EmbeddedDocumentListField(MigrationItem)

    def __str__(self):
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "uuid": self.uuid,
            "$collection": self._json_collection.name,
        }
        if self.description:
            r["description"] = self.description
        if self.migrations:
            r["migrations"] = [m.json_data for m in self.migrations]
        return r

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=[
                "name",
                "uuid",
                "$collection",
                "description",
                "migrations",
            ],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    def get_translation_map(self, target_wf):
        """
        Returns from_state -> to_state translation
        Args:
            target_wf: Target workflow
        """
        return {
            m.from_state: m.to_state
            for m in self.migrations
            if m.is_active and m.to_state.workflow == target_wf
        }
