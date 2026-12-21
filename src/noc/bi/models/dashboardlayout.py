# ----------------------------------------------------------------------
# Dashboard Layout
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pathlib import Path

# Third-party modules
from mongoengine.document import Document, EmbeddedDocument
from mongoengine.fields import EmbeddedDocumentListField, IntField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json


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

    def __str__(self):
        return self.name

    def to_json(self, *args, **kwargs):
        return {
            "name": self.name,
            "row": self.row,
            "xs": self.xs,
            "sm": self.sm,
            "md": self.md,
            "lg": self.lg,
            "height": self.height,
        }


class DashboardLayout(ModelIdMixin, Document):
    meta = {
        "collection": "dashboardlayouts",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "bi.DashboardLayout"

    _json_collection = CollectionConfig(
        name="bi.dashboardlayouts",
    )

    name = StringField()
    uuid = UUIDField(binary=True)
    description = StringField()
    # @todo: Add preview
    cells = EmbeddedDocumentListField(DashboardCell)

    def __str__(self):
        return self.name

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": self.uuid,
                "description": self.description,
                "cells": [s.to_json() for s in self.cells],
            },
            order=["name", "uuid", "description", "cells"],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)
