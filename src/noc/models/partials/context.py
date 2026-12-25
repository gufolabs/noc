# ---------------------------------------------------------------------
# Context
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import ListField, StringField


class Context(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    type = StringField()
    scope = StringField()
    reset_scopes = ListField(StringField())

    def __str__(self) -> str:
        return f"{self.type}, {self.scope}"

    def __eq__(self, other):
        return (
            self.type == other.type
            and self.scope == other.scope
            and self.reset_scopes == other.reset_scopes
        )

    @property
    def json_data(self) -> dict[str, Any]:
        return {"type": self.type, "scope": self.scope, "reset_scopes": self.reset_scopes}
