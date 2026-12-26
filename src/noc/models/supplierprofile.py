# ----------------------------------------------------------------------
# Supplier Group
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .remotesystem import RemoteSystem
from .style import Style
from .workflow import Workflow


@on_delete_check(check=[("crm.Supplier", "profile")])
class SupplierProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {"collection": "supplierprofiles", "strict": False, "auto_create_index": False}
    _model_id = "crm.SupplierProfile"
    enable_setting: ClassVar[str | None] = "enable_supplier"

    name = StringField(unique=True, required=True)
    description = StringField()
    workflow: Workflow = PlainReferenceField(Workflow, required=True)
    style: Style | None = ForeignKeyField(Style, required=False)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self) -> str:
        return self.name

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
