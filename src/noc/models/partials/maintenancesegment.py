# ---------------------------------------------------------------------
# MaintenanceSegment
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
)

from ..networksegment import NetworkSegment


class MaintenanceSegment(EmbeddedDocument):
    segment = ReferenceField(NetworkSegment, required=True)

    def __str__(self) -> str:
        return f"{self.segment}"
