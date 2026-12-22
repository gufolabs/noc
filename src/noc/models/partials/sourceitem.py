# ---------------------------------------------------------------------
# SourceItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.core.purgatorium import SOURCES
from noc.models.remotesystem import RemoteSystem


class SourceItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    source = StringField(choices=list(SOURCES), required=True)
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem, required=False)
    update_last_seen = BooleanField(default=False)
    sync_policy = StringField(choices=[("A", "All"), ("M", "Mappings Only")], default="A")
    remove_policy = StringField(
        choices=[("D", "Disable"), ("U", "Unmanaged"), ("R", "Remove")], default="D"
    )
    deny_create = BooleanField(default=False)
    is_required = BooleanField(default=False)  # Check if source required for match

    def __str__(self):
        if self.remote_system:
            return f"{self.source}#{self.remote_system.name}: ULS: {self.update_last_seen};P: {self.sync_policy};R:{self.is_required}"
        return f"{self.source}: ULS: {self.update_last_seen};P: {self.sync_policy};R:{self.is_required}"

    @property
    def json_data(self) -> dict[str, Any]:
        return {"source": self.source, "is_required": self.is_required}
