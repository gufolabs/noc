# ----------------------------------------------------------------------
# PoolItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
    StringField,
)

from ..resourcepool import ResourcePool
from ..vlanfilter import VLANFilter


class PoolItem(EmbeddedDocument):
    pool = ReferenceField(ResourcePool, required=True)
    description = StringField()
    vlan_filter = ReferenceField(VLANFilter)

    def __str__(self) -> str:
        return f"{self.pool}: {self.vlan_filter}"
