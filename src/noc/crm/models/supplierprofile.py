# ----------------------------------------------------------------------
# Supplier Group
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem
from noc.main.models.style import Style
from noc.wf.models.workflow import Workflow


@Label.model
@on_delete_check(check=[("crm.Supplier", "profile")])
class SupplierProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document):
    meta = {"collection": "supplierprofiles", "strict": False, "auto_create_index": False}
    _model_id = "crm.SupplierProfile"

    name = StringField(unique=True, required=True)
    description = StringField()
    workflow = PlainReferenceField(Workflow)
    style = ForeignKeyField(Style, required=False)
    # Labels
    labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self):
        return self.name

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, setting="enable_supplier")

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
