# ---------------------------------------------------------------------
# CheckItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    StringField,
)


class CheckItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    check = StringField(required=True)
    port = IntField(default=0)
    arg0 = StringField()

    def __str__(self) -> str:
        if self.arg0:
            return f"{self.check}:{self.port} -> {self.arg0}"
        return f"{self.check}:{self.port}"

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"check": self.check}
        if self.port:
            r["port"] = self.port
        if self.arg0:
            r["arg0"] = self.arg0
        return r
