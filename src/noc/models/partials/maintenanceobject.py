# ---------------------------------------------------------------------
# MaintenanceObject
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument

# NOC modules
from noc.core.mongo.fields import ForeignKeyField
from noc.models.managedobject import ManagedObject


class MaintenanceObject(EmbeddedDocument):
    object = ForeignKeyField(ManagedObject, required=True)

    def __str__(self):
        return f"{self.object}"
