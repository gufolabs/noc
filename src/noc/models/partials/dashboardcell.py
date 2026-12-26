# ----------------------------------------------------------------------
# DashboardCell
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import IntField, StringField


class DashboardCell(EmbeddedDocument):
    name = StringField()
    # Row number
    row = IntField(min_value=0)
    # Height
    height = IntField()
    # Extra small devices columns (Phones, <768px)
    xs = IntField()
    # Small devices columns (Tablets, <992px)
    sm = IntField()
    # Medium devices (Desktop, <1200px)
    md = IntField()
    # Large devices (Desktop, > 1200px)
    lg = IntField()

    def __str__(self) -> str:
        return str(self.name)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "row": self.row,
            "xs": self.xs,
            "sm": self.sm,
            "md": self.md,
            "lg": self.lg,
            "height": self.height,
        }
