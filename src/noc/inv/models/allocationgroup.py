# ----------------------------------------------------------------------
# AllocationGroup
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from threading import Lock

# Third-party modules
import bson
import cachetools
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem

id_lock = Lock()


@Label.model
@on_delete_check(check=[("inv.NetworkSegment", "allocation_group")])
class AllocationGroup(DocumentBiSyncMixin, Document):
    meta = {"collection": "allocationgroups", "strict": False, "auto_create_index": False}

    name = StringField(unique=True, required=True)
    description = StringField()
    # Labels
    labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    _id_cache = cachetools.TTLCache(maxsize=100, ttl=60)

    def __str__(self):
        return self.name

    @classmethod
    @cachetools.cached(_id_cache, lock=id_lock)
    def get_by_id(cls, oid: str | bson.ObjectId) -> AllocationGroup | None:
        return AllocationGroup.objects.filter(id=oid).first()

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, setting="enable_allocationgroup")
