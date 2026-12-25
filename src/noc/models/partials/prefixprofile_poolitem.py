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


class PoolItem(EmbeddedDocument):
    pool = ReferenceField(ResourcePool, required=True)
    description = StringField()
    ip_filter = StringField()

    def __str__(self) -> str:
        return f"{self.pool}: {self.ip_filter}"
