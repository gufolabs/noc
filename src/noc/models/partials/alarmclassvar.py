# ---------------------------------------------------------------------
# AlarmClassVar
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    StringField,
)


class AlarmClassVar(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField(required=True)
    description = StringField(required=False)
    default_labels = ListField(StringField())
    default = StringField(required=False)

    def __str__(self) -> str:
        return self.name

    def __eq__(self, other):
        return (
            self.name == other.name
            and self.description == other.description
            and self.default == other.default
            and set(self.default_labels) == set(other.default_labels)
        )

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"name": self.name, "description": self.description}
        if self.default:
            r["default"] = self.default
        if self.default_labels:
            r["default_labels"] = self.default_labels
        return r

    def get_config(self) -> dict[str, Any]:
        """"""
        r = {"name": self.name, "default": None}
        if self.default and self.default.startswith("="):
            # Expression
            # Check component '=component.<name>'
            _, c_name, *_ = self.default[1:].split(".", 2)
            r |= {"component": c_name, "default": self.default[1:]}
        elif self.default:
            r["default"] = self.default
        if self.default_labels:
            r["default_labels"] = list(self.default_labels)
        return r
