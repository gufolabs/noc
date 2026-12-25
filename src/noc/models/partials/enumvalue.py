# ----------------------------------------------------------------------
# EnumValue
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import IntField, StringField


class EnumValue(EmbeddedDocument):
    key = StringField()
    value = IntField()

    def __str__(self) -> str:
        return f"{self.key}: {self.value}"

    @property
    def json_data(self) -> dict[str, Any]:
        return {"key": self.key, "value": self.value}
