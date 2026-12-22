# ---------------------------------------------------------------------
# Match
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    ObjectIdField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.label import Label
from noc.models.remotesystem import RemoteSystem


class Match(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    resource_groups = ListField(ObjectIdField(required=True))
    remote_system: RemoteSystem = ReferenceField(RemoteSystem)

    def __str__(self):
        return f"{', '.join(self.labels)}"

    def get_labels(self):
        return list(Label.objects.filter(name__in=self.labels))

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.exclude_labels:
            r["labels"] = {"$all_ne": list(self.labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": list(self.resource_groups)}
        if self.remote_system:
            r["remote_system"] = self.remote_system.id
        return r
