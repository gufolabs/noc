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

from ..service import Service


class MaintenanceService(EmbeddedDocument):
    service = ReferenceField(Service, required=True)
    include_object = BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.service}"
