# ---------------------------------------------------------------------
# DataItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# Third-party modules
from bson import ObjectId
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DateTimeField,
    DictField,
    ListField,
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..remotesystem import RemoteSystem


class DataItem(EmbeddedDocument):
    source: str = StringField(required=True)
    last_update = DateTimeField(required=False)
    remote_system: RemoteSystem = PlainReferenceField(RemoteSystem, required=False)
    remote_id: str = StringField(required=False)
    labels: list[str] = ListField(StringField())
    service_groups: list[ObjectId] = ListField(ObjectIdField())
    client_groups: list[ObjectId] = ListField(ObjectIdField())
    data = DictField()
    capabilities = DictField()
    event: str = StringField(required=False)
    is_delete: bool = BooleanField(default=False)  # Delete Flag

    def __str__(self) -> str:
        if self.remote_system:
            return f"{self.source}({self.last_update})@{self.remote_system.name}:{self.remote_id}: {','.join(self.data)}"
        return f"{self.source}({self.last_update}): {','.join(self.data)}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DataItem):
            return NotImplemented
        if self.source != other.source:
            return False
        if other.remote_system and other.remote_system != self.remote_system:
            return False
        return self.data == other.data

    def __hash__(self) -> int:
        if self.remote_system:
            return hash(
                (
                    self.source,
                    str(self.remote_system.id),
                    self.remote_id,
                    frozenset(self.labels),
                    frozenset((k, v) for k, v in self.data.items()),
                )
            )
        return hash(
            (self.source, frozenset(self.labels), frozenset((k, v) for k, v in self.data.items()))
        )

    @property
    def key(self):
        if not self.remote_system:
            return self.source
        return f"{self.source}@{self.remote_system}"
