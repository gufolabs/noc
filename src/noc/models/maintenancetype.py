# ---------------------------------------------------------------------
# MaintenanceType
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
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(check=[("maintenance.Maintenance", "type")])
class MaintenanceType(ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, Document):
    _model_id = "maintenance.MaintenanceType"
    _name_cache_maxsize: ClassVar[int] = 10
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

    def __str__(self) -> str:
        return self.name
