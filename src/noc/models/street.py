# ---------------------------------------------------------------------
# Street object
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    DateTimeField,
    DictField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.comp import smart_text
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .division import Division
from .remotesystem import RemoteSystem


@on_delete_check(check=[("gis.Address", "street")])
class Street(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document):
    _model_id = "gis.Street"
    _id_cache_maxsize: ClassVar[int] = 10000
    _id_cache_ttl: ClassVar[int] = 60
    meta = {
        "collection": "streets",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["parent", "data", "remote_id"],
    }
    parent: Division | None = PlainReferenceField(Division)
    # Normalized name
    name = StringField()
    # street/town/city, etc
    short_name = StringField()
    is_active = BooleanField(default=True)
    # Additional data
    # Depends on importer
    data = DictField()
    # Reference to remote system object has been imported from
    remote_system = ReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    start_date = DateTimeField()
    end_date = DateTimeField()

    def __str__(self) -> str:
        if self.short_name:
            return f"{self.name}, {self.short_name}"
        return str(self.name)

    @property
    def full_path(self) -> str:
        if not self.parent:
            return ""
        r = [self.parent.full_path, smart_text(self)]
        return " | ".join(r)
