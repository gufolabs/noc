# ---------------------------------------------------------------------
# MaintenanceType
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from threading import Lock
from typing import ClassVar

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin

id_lock = Lock()


@on_delete_check(check=[("maintenance.Maintenance", "type")])
class MaintenanceType(DocumentByIdMixin, Document):
    _id_cache_maxsize: ClassVar[int] = 10
    _id_cache_ttl: ClassVar[int] = 60
    meta = {
        "collection": "maintenancetype",
        "strict": False,
        "auto_create_index": False,
        "legacy_collections": ["noc.maintainancetype"],
    }

    name = StringField(unique=True, required=True)
    description = StringField()
    suppress_alarms = BooleanField()
    card_template = StringField()

    _name_cache = cachetools.TTLCache(maxsize=10, ttl=60)

    def __str__(self):
        return self.name

    @classmethod
    @cachetools.cached(_name_cache, lock=id_lock)
    def get_by_name(cls, name: str) -> MaintenanceType | None:
        return MaintenanceType.objects.filter(name=name).first()
