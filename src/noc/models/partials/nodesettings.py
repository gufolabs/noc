# ---------------------------------------------------------------------
# NodeSettings
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EnumField,
    FloatField,
    StringField,
)

# NOC modules
from noc.core.topology.types import TopologyNodeType


class NodeSettings(EmbeddedDocument):
    type = EnumField(TopologyNodeType, required=True)
    id = StringField()
    x = FloatField()
    y = FloatField()

    def __str__(self) -> str:
        return f"{self.type.value}:{self.id}"
