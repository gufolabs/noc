# ---------------------------------------------------------------------
# Division object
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
    IntField,
    ListField,
    ReferenceField,
    StringField,
)
from mongoengine.queryset import QuerySet

# NOC modules
from noc.core.comp import smart_text
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .remotesystem import RemoteSystem


@on_delete_check(
    check=[("gis.Street", "parent"), ("gis.Division", "parent"), ("gis.Building", "adm_division")]
)
class Division(ModelIdMixin, DocumentByIdMixin, Document, LabelMixin):
    _model_id = "gis.Division"
    enable_setting: ClassVar[str | None] = "enable_division"
    _id_cache_maxsize: ClassVar[int] = 10000
    _id_cache_ttl: ClassVar[int] = 60
    meta = {
        "collection": "divisions",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["parent", "data", "name", "remote_id", "labels", "effective_labels"],
    }
    # Division type
    type = StringField(default="A", choices=[("A", "Administrative")])
    parent: Division | None = PlainReferenceField("self")
    # Normalized name
    name = StringField()
    # street/town/city, etc
    short_name = StringField()
    is_active = BooleanField(default=True)
    # Division level
    level = IntField()
    # Additional data
    # Depends on importer
    data = DictField()
    start_date = DateTimeField()
    end_date = DateTimeField()
    # Reference to remote system object has been imported from
    remote_system = ReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())

    def __str__(self) -> str:
        if self.short_name:
            return self.short_name
        return str(self.name)

    def get_children(self) -> QuerySet[Division]:
        return Division.objects.filter(parent=self.id)

    @classmethod
    def get_top(cls, type: str = "A") -> QuerySet[Division]:
        return Division.objects.filter(parent__exists=False, type=type)

    def get_buildings(self):
        from .building import Building

        return Building.objects.filter(adm_division=self.id).order_by("sort_order")

    @classmethod
    def update_levels(cls) -> None:
        """
        Update divisions levels
        """

        def _update(root, level) -> None:
            if root.level != level:
                root.level = level
                root.save()
            for c in root.get_children():
                _update(c, level + 1)

        for d in cls.get_top():
            _update(d, 0)

    @property
    def full_path(self) -> str:
        r = [smart_text(self)]
        p = self.parent
        while p:
            r = [smart_text(p), *r]
            p = p.parent
        return " | ".join(r)
