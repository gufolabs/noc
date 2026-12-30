# ---------------------------------------------------------------------
# ModeItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)


class ModeItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField()
    description = StringField(required=False)
    is_default = BooleanField(default=False)

    def __str__(self) -> str:
        return str(self.name)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"name": self.name}
        if self.description:
            r["description"] = self.description
        if self.is_default:
            r["is_default"] = self.is_default
        return r
