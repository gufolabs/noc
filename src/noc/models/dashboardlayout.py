# ----------------------------------------------------------------------
# Dashboard Layout
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import EmbeddedDocumentListField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.prettyjson import to_json

from .partials.dashboardcell import DashboardCell  # noqa: F401


class DashboardLayout(ModelIdMixin, CollectionMixin, Document):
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

    def __str__(self) -> str:
        return str(self.name)

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": self.uuid,
                "description": self.description,
                "cells": [s.to_dict() for s in self.cells],
            },
            order=["name", "uuid", "description", "cells"],
        )
