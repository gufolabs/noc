# ---------------------------------------------------------------------
# EventClassificationRuleVar
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..enumeration import Enumeration


class EventClassificationRuleVar(EmbeddedDocument):
    meta = {"strict": False}
    name = StringField(required=True)
    convert = StringField(
        choices=[
            ("ifindex", "Resolve ifindex"),
            ("enum", "Enum"),
            ("bin_mac", "Binary to MAC"),
        ],
        required=False,
    )
    enum = PlainReferenceField(Enumeration)
    value = StringField(required=False)

    def __str__(self) -> str:
        return self.name

    def __eq__(self, other):
        return self.name == other.name and self.value == other.value

    @property
    def json_data(self) -> dict[str, str | None]:
        return {"name": self.name, "value": self.value}
