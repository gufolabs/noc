# ----------------------------------------------------------------------
# Supplier
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.wf.decorator import workflow
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem
from noc.models_spike.project import Project
from noc.wf.models.state import State

from .supplierprofile import SupplierProfile


@Label.model
@workflow
@on_delete_check(
    check=[
        ("inv.Channel", "supplier"),
        ("phone.PhoneRange", "supplier"),
        ("sa.Service", "supplier"),
    ]
)
class Supplier(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document):
    meta = {
        "collection": "suppliers",
        "indexes": ["name", "labels", "effective_labels"],
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "crm.Supplier"

    name = StringField()
    description = StringField()
    is_affilated = BooleanField(default=False)
    profile = PlainReferenceField(SupplierProfile)
    state = PlainReferenceField(State)
    project = ForeignKeyField(Project)
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())

    def __str__(self):
        return self.name

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, setting="enable_supplier")

    def get_css_class(self) -> str | None:
        return self.profile.get_css_class() if self.profile else None
