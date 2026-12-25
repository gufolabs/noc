# ---------------------------------------------------------------------
# EventClassVar
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    StringField,
)

# NOC modules
from noc.core.models.valuetype import ValueType


class EventClassVar(EmbeddedDocument):
    meta = {"strict": False}
    name = StringField(required=True)
    description = StringField(required=False)
    type: ValueType = EnumField(ValueType, required=True)
    required = BooleanField(required=True)
    match_suppress = BooleanField(default=False)

    def __str__(self) -> str:
        return self.name

    def __eq__(self, other):
        return (
            self.name == other.name
            and self.description == other.description
            and self.type == other.type
            and self.required == other.required
            and self.match_suppress == other.match_suppress
        )
