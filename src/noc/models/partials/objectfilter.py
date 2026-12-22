# ---------------------------------------------------------------------
# ObjectFilter
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.cpe import CPE
from noc.models.managedobject import ManagedObject
from noc.models.networksegment import NetworkSegment
from noc.models.object import Object
from noc.models.resourcegroup import ResourceGroup


class ObjectFilter(EmbeddedDocument):
    segment = ReferenceField(NetworkSegment, required=False)
    resource_group = ReferenceField(ResourceGroup, required=False)
    managed_object = ForeignKeyField(ManagedObject, required=False)
    container = ReferenceField(Object)
    cpe = ReferenceField(CPE)

    def __str__(self):
        return (
            f"Segment: {self.segment}; Group: {self.resource_group}; "
            f"ManagedObject: {self.managed_object}; Container: {self.container}"
        )
