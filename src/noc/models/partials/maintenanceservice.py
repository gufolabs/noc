# ---------------------------------------------------------------------
# MaintenanceService
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    ReferenceField,
)

# NOC modules
from noc.models.service import Service


class MaintenanceService(EmbeddedDocument):
    service = ReferenceField(Service, required=True)
    include_object = BooleanField(default=False)

    def __str__(self):
        return f"{self.service}"
