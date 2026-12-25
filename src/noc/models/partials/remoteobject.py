# ---------------------------------------------------------------------
# RemoteObject
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class RemoteObject(EmbeddedDocument):
    model_id: str = StringField(
        required=True,
        choices=["sa.ManagedObject", "sa.Service", "inv.NetworkSegment"],
    )
    remote_id: str = StringField(required=True)
    name: str = StringField(required=False)

    def __str__(self) -> str:
        if self.name:
            return f"{self.model_id}@{self.remote_id} ({self.name})"
        return f"{self.model_id}@{self.remote_id}"
