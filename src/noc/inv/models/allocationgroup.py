# ----------------------------------------------------------------------
# AllocationGroup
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
from noc.core.mongo.fields import PlainReferenceField
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem


@Label.model
@on_delete_check(check=[("inv.NetworkSegment", "allocation_group")])
class AllocationGroup(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document):
    meta = {"collection": "allocationgroups", "strict": False, "auto_create_index": False}
    _model_id = "inv.AllocationGroup"

    name = StringField(unique=True, required=True)
    description = StringField()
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
        return Label.get_effective_setting(label, setting="enable_allocationgroup")
