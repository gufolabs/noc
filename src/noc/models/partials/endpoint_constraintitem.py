# ----------------------------------------------------------------------
# ConstraintItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    StringField,
)


class ConstraintItem(EmbeddedDocument):
    name = StringField()
    values = ListField(StringField())

    def __str__(self) -> str:
        return f"{self.name} = [{', '.join(v for v in self.values)}]"

    # NOC convention: partial to_json() returns a dict, not a JSON string
    # ty: ignore[incompatible-method-override]
    def to_json(self) -> dict[str, Any]:
        return {"name": self.name, "values": list(self.values)}
