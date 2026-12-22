# ---------------------------------------------------------------------
# ProtocolVariantItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EmbeddedDocumentListField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.partials.objectmodel_modelattr import ModelAttr
from noc.models.protocol import Protocol


class ProtocolVariantItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    protocol: Protocol = PlainReferenceField(Protocol, required=True)
    discriminator = StringField(required=False)
    direction = StringField(choices=[">", "<", "*"], default="*")
    data = EmbeddedDocumentListField(ModelAttr)
    modes: list[str] | None = ListField(StringField(), required=False)

    def __str__(self):
        return self.code

    def __hash__(self):
        return hash(self.code)

    @property
    def code(self) -> str:
        r: list[str] = []
        if self.direction != "*":
            r.append(self.direction)
        r.append(self.protocol.code)
        if self.discriminator:
            r.append(self.discriminator)
        c = "::".join(r)
        if self.modes:
            c = f"{c} ({', '.join(self.modes)})"
        return c

    @property
    def json_data(self) -> dict[str, Any]:
        r: dict[str, Any] = {
            "protocol__code": self.protocol.code,
            "direction": self.direction,
        }
        if self.discriminator:
            r["discriminator"] = self.discriminator
        if self.modes:
            r["modes"] = self.modes
        return r

    def __eq__(self, other):
        r = self.protocol.id == other.protocol.id and self.direction == other.direction
        if not self.discriminator:
            return r
        return r and self.discriminator == other.discriminator

    def __contains__(self, item) -> bool:
        r = self.protocol.id == item.protocol.id and self.direction != item.direction
        if not self.discriminator:
            return r
        return r and self.discriminator == item.discriminator

    @property
    def is_inbound(self) -> bool:
        """
        Check if protocol is inbound only.
        """
        return self.direction == ">"

    @property
    def is_outbound(self) -> bool:
        """
        Check if protocol is outbound only.
        """
        return self.direction == "<"

    @property
    def is_bidi(self) -> bool:
        """
        Check if protocol is bidirectional.
        """
        return self.direction == "*"
