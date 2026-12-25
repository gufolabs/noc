# ----------------------------------------------------------------------
# DiscriminatorAttr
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
    StringField,
)


class DiscriminatorAttr(EmbeddedDocument):
    code: str = StringField(required=True)
    limit: int = IntField(default=1)

    def __str__(self) -> str:
        return self.code

    @property
    def json_data(self) -> dict[str, Any]:
        return {"code": self.code, "data": [d.json_data for d in self.data]}
