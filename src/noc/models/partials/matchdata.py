# ---------------------------------------------------------------------
# MatchData
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class MatchData(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    field = StringField(required=True)
    op = StringField(choices=["regex", "contains", "==", "!=", "gte", "lte"], default="eq")
    value = StringField(required=True)

    def __str__(self) -> str:
        return f"{self.field} {self.op} {self.value}"

    def is_match(self, data):
        if self.field not in data:
            return False
        value = data[self.field]
        if self.op == "regex":
            return bool(re.match(self.value, value))
        if self.op == "contains":
            return value in self.value
        if self.op == "gte":
            return int(value) >= int(self.value)
        if self.op == "lte":
            return int(value) <= int(self.value)
        return value == self.value

    @property
    def json_data(self) -> dict[str, Any]:
        return {"field": self.field, "op": self.op, "value": self.value}
