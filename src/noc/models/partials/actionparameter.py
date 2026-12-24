# ----------------------------------------------------------------------
# ActionParameter
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    StringField,
)

# NOC modules
from noc.core.models.valuetype import ValueType


class ActionParameter(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    name = StringField()
    type: ValueType = EnumField(ValueType, required=True)
    multi = BooleanField(default=False)
    description = StringField()
    is_required = BooleanField(default=True)
    default = StringField()
    scope = StringField(required=False)
    scope_command = StringField()
    scope_exit = StringField()

    def __str__(self) -> str:
        return f"{self.name} ({self.type})"

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "type": self.type.value,
            "multi": self.multi,
            "description": self.description,
            "is_required": self.is_required,
        }
        if self.default is not None:
            r["default"] = self.default
        if self.scope:
            r["scope"] = self.scope
        if self.scope_command:
            r["scope_command"] = self.scope_command
        return r
