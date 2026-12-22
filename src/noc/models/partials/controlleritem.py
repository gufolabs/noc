# ----------------------------------------------------------------------
# ControllerItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.managedobject import ManagedObject


class ControllerItem(EmbeddedDocument):
    managed_object: ManagedObject = ForeignKeyField(ManagedObject)
    local_id: str = StringField()
    interface = StringField()
    is_active: bool = BooleanField(default=True)

    def __str__(self):
        return f"{self.managed_object.name}: {self.local_id}"

    def get_interface(self):
        if not self.interface:
            return None
        return self.managed_object.get_interface(self.interface)
