# ----------------------------------------------------------------------
# TransitionVertex
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
)


class TransitionVertex(EmbeddedDocument):
    # vertex coordinates
    x = IntField(default=0)
    y = IntField(default=0)

    def __str__(self) -> str:
        return f"{self.x}, {self.y}"

    def json_data(self) -> dict[str, Any]:
        return {
            "x": self.x,
            "y": self.y,
        }

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))
