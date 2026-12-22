# ---------------------------------------------------------------------
# Component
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
    StringField,
)

# NOC modules
from noc.models.partials.componentargs import ComponentArgs


class Component(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    name = StringField(required=True)
    model = StringField(required=True)
    args = EmbeddedDocumentListField(ComponentArgs)

    def __str__(self):
        return self.name

    def __eq__(self, other):
        return self.name == other.name and self.model == other.model and self.args == other.args

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "model": self.model,
            "args": [{"param": a["param"], "var": a["var"]} for a in self.args],
        }
