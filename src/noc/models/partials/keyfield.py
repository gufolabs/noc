# ---------------------------------------------------------------------
# KeyField
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField


class KeyField(EmbeddedDocument):
    # Table field name
    field_name = StringField()
    # Model reference, i.e. sa.ManagedObject
    model = StringField()

    def __str__(self) -> str:
        return str(self.field_name)

    def to_dict(self) -> dict[str, Any]:
        return {"field_name": self.field_name, "model": self.model}

    @property
    def field_type(self) -> str:
        return "UInt64"
