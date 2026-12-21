# ---------------------------------------------------------------------
# Facade
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import threading
from pathlib import Path
from typing import Any, ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.facade.utils import SLOT_PREFIX_LEN, is_slot_id, slot_to_id
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json
from noc.core.svg import SVG

id_lock = threading.Lock()


@on_delete_check(
    check=[
        ("inv.ConnectionType", "male_facade"),
        ("inv.ConnectionType", "female_facade"),
        ("inv.ObjectModel", "front_facade"),
        ("inv.ObjectModel", "rear_facade"),
    ]
)
class Facade(ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, Document):
    _model_id = "inv.Facade"
    _name_cache_maxsize: ClassVar[int] = 1000
    meta = {
        "collection": "facades",
        "strict": False,
        "auto_create_index": False,
    }

    _json_collection = CollectionConfig(
        name="inv.facades",
    )

    name = StringField(unique=True, required=True)
    # Global ID
    uuid = UUIDField(binary=True)
    description = StringField()
    # Image data
    data = StringField(required=True)
    # List of slots found
    slots = ListField(StringField(), required=False)

    def __str__(self) -> str:
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
        }
        if self.description:
            r["description"] = self.description
        r["data"] = self.data
        return r

    def to_json(self) -> str:
        return to_json(self.json_data, order=["name", "$collection", "uuid", "description", "data"])

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    def save(self, *args, **kwargs):
        # Calculate slots
        if self.data:
            svg = SVG.from_string(self.data)
            self.slots = sorted(x[SLOT_PREFIX_LEN:] for x in svg.iter_id() if is_slot_id(x))
        super().save(*args, **kwargs)

    def has_slot(self, name: str) -> bool:
        """
        Check if the facade has slot `name`.
        """
        if not self.slots:
            return False
        return slot_to_id(name)[SLOT_PREFIX_LEN:] in self.slots
