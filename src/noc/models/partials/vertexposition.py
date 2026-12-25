# ---------------------------------------------------------------------
# VertexPosition
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    FloatField,
)


class VertexPosition(EmbeddedDocument):
    x = FloatField()
    y = FloatField()

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"
